import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from typing import Dict, Any
from agents.bns_rag_agent import BNSRagEngine
from agents.bns_sql_agent import SQLAgent
from agents.bns_web_agent import InternetSearchAgent
from agents.bns_reasoning_agent import ReasoningAgent
from agents.bns_synthesizer_agent import AnswerSynthesizerAgent

class OrchestratorAgent:
    def __init__(self, rag_dir="sections", db_path="sample.db"):
        self.rag_agent = BNSRagEngine(directory=rag_dir)
        self.sql_agent = SQLAgent(db_path=db_path)
        self.web_agent = InternetSearchAgent()
        self.reason_agent = ReasoningAgent()
        self.synthesizer = AnswerSynthesizerAgent()

    def route(self, query: str) -> Dict[str, bool]:
        q = query.lower()
        use_rag = False
        use_sql = False
        use_web = False
        use_reasoning = False
        rag_keywords = ["explain", "define", "section", "bns", "act", "law", "policy", "rule", "regulation"]
        if any(k in q for k in rag_keywords): use_rag = True
        sql_keywords = ["how many", "count", "list employees", "database", "record", "eligible", "salary"]
        if any(k in q for k in sql_keywords): use_sql = True
        web_keywords = ["latest", "current", "trend", "news", "update", "2024", "today"]
        if any(k in q for k in web_keywords): use_web = True
        reasoning_keywords = ["what is", "why", "difference", "explain rag", "cosine similarity", "theory"]
        if any(k in q for k in reasoning_keywords) and not use_rag and not use_web: use_reasoning = True
        if not (use_rag or use_sql or use_web or use_reasoning): use_reasoning = True
        return {"rag": use_rag, "sql": use_sql, "web": use_web, "reasoning": use_reasoning}

    def process(self, query: str) -> Dict[str, Any]:
        routing = self.route(query)
        logs = {"routing": routing, "results": {}}
        rag_results = []
        sql_results = []
        web_results = []
        reason_results = ""

        if routing["rag"]:
            rag_results = self.rag_agent.retrieve_docs(query=query, top_k=3)
            logs["results"]["rag_docs"] = [f"{r.doc_id}-{r.chunk_id}" for r in rag_results]

        if routing["sql"]:
            sql_query = self.generate_sql_query(query)
            sql_results = self.sql_agent.sql_query_tool(sql_query)
            logs["results"]["sql_rows"] = len(sql_results)

        if routing["web"]:
            web_results = self.web_agent.web_search(query, top_k=3)
            logs["results"]["web_hits"] = len(web_results)

        if routing["reasoning"]:
            reason_results = self.reason_agent.llm_reason(query)
            logs["results"]["reasoning_used"] = True

        final_answer = self.synthesizer.synthesize(
            question=query,
            rag_chunks=rag_results,
            sql_rows=sql_results,
            web_snippets=web_results,
            reasoning=reason_results
        )

        return {"answer": final_answer, "logs": logs}

    def generate_sql_query(self, query: str) -> str:
        q = query.lower()
        is_bns = any(k in q for k in [
            "bns", "bharatiya nyaya sanhita", "bharitya nyaya sahita",
            "bns act", "bns section", "new ipc", "nyaya sanhita"
        ])

        crime_keywords = [
            "murder", "theft", "rape", "kidnapping", "assault",
            "fraud", "cheating", "robbery", "forgery", "harassment",
            "dowry", "threat", "violence", "harm"
        ]

        detected_crime = None
        for crime in crime_keywords:
            if crime in q:
                detected_crime = crime
                break

        if detected_crime is None:
            search_term = q.replace("bns", "").replace("bharatiya nyaya sanhita", "").strip()
            return f"""
            SELECT *
            FROM bns_act_sections
            WHERE description LIKE '%{search_term}%'
               OR title LIKE '%{search_term}%'
            LIMIT 5;
            """

        if is_bns and detected_crime:
            return f"""
            SELECT *
            FROM bns_act_sections
            WHERE description LIKE '%{detected_crime}%'
               OR title LIKE '%{detected_crime}%'
            LIMIT 5;
            """

        if detected_crime:
            return f"""
            SELECT *
            FROM bns_act_sections
            WHERE description LIKE '%{detected_crime}%'
               OR title LIKE '%{detected_crime}%'
            LIMIT 5;
            """

        return "SELECT description FROM bns_act_sections LIMIT 5;"

orch = OrchestratorAgent()
# response = orch.process("How many year person will go to jail if murder commited")
# response = orch.process("How many year person will go to jail if murder commited")
# response = orch.process("what is punisment of murder")
response = orch.process("can you count all sections in BNS")
print("response is : ")
print(response["answer"])
print(response["logs"])
