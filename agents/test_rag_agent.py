from agents.bns_rag_agent import BNSRagEngine

rag = BNSRagEngine(directory="sections")  

query = "Explain murder"
results = rag.retrieve_docs(query=query, top_k=3)
for r in results:
    print(f"\n📄 {r.doc_id} (Chunk {r.chunk_id}):")
    print(r.text)
