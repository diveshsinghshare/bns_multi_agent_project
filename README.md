# BNS Multi-Agent RAG System

A modular **BNS-focused multi-agent system** that combines document retrieval, SQL lookup, web search, and LLM reasoning to answer queries related to **Bharatiya Nyaya Sanhita (BNS)** and legal topics.

##  Architecture

- **BNS Orchestrator**  
  Routes user queries to all agents (BNS-RAG, BNS-SQL, BNS-Web, BNS-Reasoning)

- **BNS RAG Agent**  
  Retrieves relevant BNS document sections (TXT) using embeddings + ChromaDB

- **BNS SQL Agent**  
  Fetches factual data from the BNS SQLite database (sections, punishments, references)

- **BNS Web Agent**  
  Performs live legal web search using SerpAPI

- **BNS Reasoning Agent**  
  Uses LLM understanding for conceptual or high-level BNS queries

- **BNS Answer Synthesizer**  
  Combines outputs from all agents into one final grounded response

- **BNS Feedback Memory**  
  Stores user feedback, embeds it, and re-ranks future retrievals using ChromaDB

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+  
- `.env` file containing:

```text
OPENAI_API_KEY=your_openai_api_key
SERPAPI_API_KEY=your_serpapi_key
