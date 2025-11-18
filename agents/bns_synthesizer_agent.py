import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from typing import List, Dict
from dotenv import load_dotenv
from agents.bns_web_agent import InternetSearchAgent
from agents.bns_sql_agent import SQLAgent
from agents.bns_rag_agent import BNSRagEngine
from agents.bns_reasoning_agent import ReasoningAgent   # ✅ NEW AGENT ADDED


# -----------------------------
# AGENT C — ANSWER SYNTHESIZER
# -----------------------------
class AnswerSynthesizerAgent:
    """
    Agent C — Combines:
    - RAG chunks (Agent A)
    - SQL rows (Agent B)
    - Web search snippets (Agent D)
    - Reasoning Agent (Agent E)
    - User question

    Produces final structured answer with citations.
    """

    def synthesize(
        self,
        question: str,
        rag_chunks: List[object] = None,
        sql_rows: List[Dict] = None,
        web_snippets: List[str] = None,
        reasoning: str = None    
    ) -> str:

        rag_chunks = rag_chunks or []
        sql_rows = sql_rows or []
        web_snippets = web_snippets or []

        final_answer = f"## 🔍 Final Answer for: **{question}**\n\n"
        citations = []

        # ------------------------------------
        # 🧠 0️⃣ Reasoning Agent (NEW)
        # ------------------------------------
        if reasoning:
            final_answer += "### 🧠 Reasoning Summary (AI Thinking)\n"
            final_answer += f"- {reasoning.strip()}\n\n"
            citations.append("Reasoning Agent")
        else:
            final_answer += "### 🧠 No reasoning generated.\n\n"

        # ------------------------------------
        # 1️⃣ RAG (Agent A)
        # ------------------------------------
        if rag_chunks:
            final_answer += "### 📘 Insights from BNS Document Sections (RAG)\n"
            for chunk in rag_chunks:
                final_answer += f"- {chunk.text.strip()}\n"
                final_answer += f"  - *Citation:* `{chunk.doc_id} (chunk {chunk.chunk_id})`\n\n"
                citations.append(f"RAG → {chunk.doc_id}")
        else:
            final_answer += "### 📘 No relevant document chunks found.\n\n"

        # ------------------------------------
        # 2️⃣ SQL (Agent B)
        # ------------------------------------
        if sql_rows:
            final_answer += "### 🗄️ Insights from SQL Database (BNS DB)\n"
            for row in sql_rows:
                formatted = ", ".join(f"{k}: {v}" for k, v in row.items())
                final_answer += f"- {formatted}\n"
            final_answer += "  - *Citation:* `SQL Database`\n\n"
            citations.append("SQL Database")
        else:
            final_answer += "### 🗄️ No SQL results found.\n\n"

        # ------------------------------------
        # 3️⃣ Web Search (Agent D)
        # ------------------------------------
        if web_snippets:
            final_answer += "### 🌐 Insights from Web Search\n"
            for s in web_snippets:
                final_answer += f"- {s}\n"
            final_answer += "  - *Citation:* `Web Search`\n\n"
            citations.append("Web Search")
        else:
            final_answer += "### 🌐 No web search results found.\n\n"

        # ------------------------------------
        # 4️⃣ Final Citations
        # ------------------------------------
        final_answer += "---\n## 📚 Citations Used:\n"
        if citations:
            for c in citations:
                final_answer += f"- {c}\n"
        else:
            final_answer += "- No citations available.\n"

        return final_answer



# ---------------------------------------------------------
# ⭐️ Example usage (ALL AGENTS WORKING TOGETHER)
# ---------------------------------------------------------
if __name__ == "__main__":

    load_dotenv()
    question = "Explain murder under BNS"

    # ------------------- Agent D (Web Search) --------------------
    web_agent = InternetSearchAgent()
    web_snippets = web_agent.web_search(question, top_k=3)

    # ------------------- Agent B (SQL) ---------------------------
    sql_agent = SQLAgent(db_path="sample.db")
    sql_query = "SELECT * FROM bns_act_sections WHERE description LIKE '%murder%' LIMIT 5;"
    sql_results = sql_agent.sql_query_tool(sql_query)

    # ------------------- Agent A (RAG) ---------------------------
    rag = RAGEngine(directory="sections")
    rag_chunks = rag.retrieve_docs(question, top_k=3)

    # ------------------- NEW Agent E (Reasoning Agent) ----------
    reason_agent = ReasoningAgent()
    reasoning_text = reason_agent.think(question, rag_chunks, sql_results, web_snippets)

    # ------------------- Agent C (Synthesizer) -------------------
    synthesizer = AnswerSynthesizerAgent()
    answer = synthesizer.synthesize(
        question=question,
        rag_chunks=rag_chunks,
        sql_rows=sql_results,
        web_snippets=web_snippets,
        reasoning=reasoning_text    # ✅ NEW ARG ADDED
    )

    print("\n\n========== FINAL SYNTHESIZED ANSWER ==========\n")
    print(answer)
    print("\n==============================================\n")
