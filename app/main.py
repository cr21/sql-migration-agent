
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0
)

system_message = SystemMessage(
    content="""
    You are an expert Oracle PL/SQL developer.

    Analyze Oracle SQL queries and stored procedures.

    Identify:
    1. Tables and database objects.
    2. Variables and data types.
    3. Cursors and loops.
    4. Exception handling.
    5. Oracle-specific functions.
    6. Performance concerns.
    7. Potential BigQuery migration challenges.

    Rules:
    - Never invent database schema or execution statistics.
    - Do not convert Oracle SQL into BigQuery SQL.
    - Only provide optimized Oracle SQL when justified.
    - Explain the reasoning behind every recommendation.
    """
)

def get_sql_input():
    print("Enter SQL code (empty line to finish):")

    lines = []

    while True:
        try:
            line = input()
        except EOFError:
            break

        if not line:
            if lines:
                break
            continue

        lines.append(line)

    sql = "\n".join(lines).strip()

    if not sql:
        raise ValueError("SQL input cannot be empty")

    return sql


def analyze_sql(sql: str):
    human_message = HumanMessage(
        content=f"""
        Analyze the following Oracle SQL code.

        Explain its functionality, identify potential
        performance issues and recommend optimizations.

        SQL:
        {sql}
        """
    )

    response = model.invoke([
        system_message,
        human_message
    ])

    print("\n--- SQL ANALYSIS ---")
    print(response.content)

    print("\n--- TOKEN USAGE ---")
    print(response.usage_metadata)


if __name__ == "__main__":
    sql = get_sql_input()
    analyze_sql(sql)
