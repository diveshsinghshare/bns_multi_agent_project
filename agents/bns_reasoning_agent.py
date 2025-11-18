# ============================================
# Agent E — Reasoning Agent (LLM-Only Knowledge)
# ============================================

from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

class ReasoningAgent:
    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.3):
        """
        Pure reasoning agent — uses only LLM internal knowledge.
        No RAG, No SQL, No Web search.
        """
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature
        )

    def llm_reason(self, query: str) -> str:
        """
        Returns explanation using only the LLM's own pre-trained knowledge.
        """
        try:
            response = self.llm.invoke(query)
            return response.content
        except Exception as e:
            return f"[Agent E Error] {str(e)}"
            

# ======================
# Example Usage
# ======================
if __name__ == "__main__":
    load_dotenv()
    agent = ReasoningAgent()

    question = "Explain cosine similarity in simple words."
    answer = agent.llm_reason(question)

    print("\n🔍 Reasoning Agent Output:")
    print(answer)
