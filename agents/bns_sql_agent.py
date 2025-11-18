
import sqlite3
from typing import List, Dict

class SQLAgent:
    def __init__(self, db_path: str = "sample.db"):
        """
        Initialize the SQL Agent with path to SQLite database.
        """
        self.db_path = db_path

    def sql_query_tool(self, sql: str) -> List[Dict]:
        """
        Execute a SELECT SQL query and return list of dicts.
        Handles errors safely.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Access columns by name
            cursor = conn.cursor()

            # Only allow SELECT queries
            if not sql.strip().lower().startswith("select"):
                raise ValueError("Only SELECT queries are allowed.")

            cursor.execute(sql)
            rows = cursor.fetchall()
            result = [dict(row) for row in rows]

            return result

        except sqlite3.Error as e:
            print(f"SQL Error: {e}")
            return []

        finally:
            if conn:
                conn.close()


# ----------------------------
# USAGE EXAMPLE
# ----------------------------
if __name__ == "__main__":
    agent = SQLAgent(db_path="sample.db")

    query = "SELECT * FROM bns_act_sections WHERE description LIKE '%murder%' LIMIT 5;"
    results = agent.sql_query_tool(query)

    for row in results:
        print(f"  {row} \n \n")
