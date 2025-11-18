import os
from dotenv import load_dotenv
import chromadb
from chromadb.config import Settings
from openai import OpenAI
import numpy as np

class FeedbackMemory:
    def __init__(self, collection_name="feedback_memory"):
        load_dotenv()
        self.openai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.client = chromadb.Client(
            Settings(persist_directory="chroma_feedback", is_persistent=True)
        )
        if collection_name in [c.name for c in self.client.list_collections()]:
            self.col = self.client.get_collection(collection_name)
        else:
            self.col = self.client.create_collection(name=collection_name)

    def add_feedback(self, user_query: str, response: str, score: float):
        text = user_query + " || " + response
        emb = self.openai.embeddings.create(
            model="text-embedding-3-small",
            input=text
        ).data[0].embedding
        feedback_id = f"fb_{np.random.randint(10**9)}"
        self.col.add(
            ids=[feedback_id],
            embeddings=[emb],
            metadatas=[{"score": score, "query": user_query}],
            documents=[text]
        )

    def get_similar_feedback(self, user_query: str, top_k: int = 5):
        emb = self.openai.embeddings.create(
            model="text-embedding-3-small",
            input=user_query
        ).data[0].embedding
        results = self.col.query(
            query_embeddings=[emb],
            n_results=top_k
        )
        sims = []
        for i, fid in enumerate(results["ids"][0]):
            sims.append({
                "feedback_id": fid,
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            })
        return sims

    def rerank_candidates(self, candidates: list, query: str):
        """
        Example re-ranking: boost candidates that are similar to good feedback.
        `candidates` is a list of dicts: [{"doc": str, ...}, …]
        """
        sim_fb = self.get_similar_feedback(query, top_k=3)
        good_fb = [f for f in sim_fb if f["metadata"].get("score", 0) > 0.5]
        if not good_fb:
            return candidates

        # compute embedding for each candidate doc
        doc_embs = [
            self.openai.embeddings.create(model="text-embedding-3-small", input=c["doc"]).data[0].embedding
            for c in candidates
        ]
        fb_embs = [self.openai.embeddings.create(model="text-embedding-3-small", input=f["text"]).data[0].embedding for f in good_fb]

        # simple boosting: add similarity of candidate to feedback
        new_scores = []
        for d_emb in doc_embs:
            score = 0
            for f_emb in fb_embs:
                score += np.dot(d_emb, f_emb)  # cosine-ish if normalized
            new_scores.append(score)

        # sort by this new score
        ranked = [c for _, c in sorted(zip(new_scores, candidates), key=lambda x: x[0], reverse=True)]
        return ranked

# ---------------------
# Example Usage
# ---------------------
if __name__ == "__main__":
    fb = FeedbackMemory()

    # user gives feedback
    fb.add_feedback("What is BNS?", "BNS is Bharatiya Nyaya Sanhita 2023 …", 0.9)
    fb.add_feedback("What is murder under BNS?", "Murder under section …", 0.2)

    # find similar feedback for a new query
    sims = fb.get_similar_feedback("Explain BNS act")
    print("Similar feedback:", sims)

    # re-rank some docs based on feedback
    docs = [
        {"doc": "BNS section 1 details …"},
        {"doc": "BNS section murder …"},
        {"doc": "Some unrelated act …"}
    ]
    ranked = fb.rerank_candidates(docs, "Tell me about BNS murder law")
    print("Re-ranked docs:", ranked)
