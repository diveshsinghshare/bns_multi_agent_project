import os
from typing import List
from dotenv import load_dotenv
import chromadb
from chromadb.config import Settings
from openai import OpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from concurrent.futures import ThreadPoolExecutor, as_completed


class DocumentChunk:
    def __init__(self, doc_id: str, chunk_id: int, text: str):
        self.doc_id = doc_id
        self.chunk_id = chunk_id
        self.text = text

    def to_dict(self):
        return {
            "doc_id": self.doc_id,
            "chunk_id": self.chunk_id,
            "text": self.text
        }


class BNSRagEngine:
    def __init__(self, directory: str = "sections"):
        load_dotenv()
        self.directory = directory
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.embedding_model = "text-embedding-3-small"

        # Persistent ChromaDB
        self.client = chromadb.Client(
            Settings(
                persist_directory="chroma_store",
                is_persistent=True
            )
        )

        # Collection handling
        collections = [c.name for c in self.client.list_collections()]
        if "rag_documents" in collections:
            self.collection = self.client.get_collection("rag_documents")
        else:
            self.collection = self.client.create_collection("rag_documents")

        # Load docs once
        
        if self.collection.count() == 0:
            print("📥 No embeddings found — loading documents with threading...")
        else:
            print("🟢 ChromaDB already has embeddings. Skipping loader.")

    # ---------------------------------------------------
    # Multi-threaded loader
    # ---------------------------------------------------
    def load_documents(self):
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

        # Gather documents first
        documents = []
        print(f"📂 Scanning folder: {self.directory}")

        for filename in os.listdir(self.directory):
            if not filename.lower().endswith(".txt"):
                continue

            file_path = os.path.join(self.directory, filename)

            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()

            docs = splitter.split_text(text)
            documents.append((filename, docs))
            print(f"📄 {filename} → {len(docs)} chunks")

        # Thread pool for embeddings
        print("\n⚡ Embedding all chunks using ThreadPool...\n")

        def embed_task(filename, chunk_id, chunk_text):
            """Function executed inside threads."""
            embedding = self.openai_client.embeddings.create(
                model=self.embedding_model,
                input=chunk_text
            ).data[0].embedding

            doc_id = f"{filename}_{chunk_id}"

            return {
                "id": doc_id,
                "embedding": embedding,
                "metadata": {"source": filename, "chunk_id": chunk_id},
                "document": chunk_text
            }

        # ----------------------------
        # Build all tasks
        # ----------------------------
        futures = []
        with ThreadPoolExecutor(max_workers=8) as executor:
            for filename, chunks in documents:
                for i, chunk in enumerate(chunks):
                    futures.append(
                        executor.submit(embed_task, filename, i, chunk)
                    )

            # Collect results as they complete
            embedded_results = []
            for future in as_completed(futures):
                embedded_results.append(future.result())

        # ----------------------------
        # Add to ChromaDB in bulk
        # ----------------------------
        print("\n💾 Saving embeddings to ChromaDB...")

        self.collection.add(
            ids=[r["id"] for r in embedded_results],
            embeddings=[r["embedding"] for r in embedded_results],
            metadatas=[r["metadata"] for r in embedded_results],
            documents=[r["document"] for r in embedded_results]
        )

        print("✔ All documents loaded and indexed successfully.")

    # ---------------------------------------------------
    # Retrieve documents
    # ---------------------------------------------------
    def retrieve_docs(self, query: str, top_k: int = 5) -> List[DocumentChunk]:
        q_embed = self.openai_client.embeddings.create(
            model=self.embedding_model,
            input=query
        ).data[0].embedding

        results = self.collection.query(
            query_embeddings=[q_embed],
            n_results=top_k
        )

        chunks = []
        for i in range(len(results["ids"][0])):
            chunks.append(DocumentChunk(
                doc_id=results["ids"][0][i],
                chunk_id=i,
                text=results["documents"][0][i]
            ))

        return chunks
