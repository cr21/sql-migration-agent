
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from app.schemas import SQLAnalysis
from app.prompts import sql_analysis_prompt, sql_optimization_prompt
from typing import cast

load_dotenv()

model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0
)

# Bind structured output schema
structured_model = model.with_structured_output(
    SQLAnalysis,
    include_raw=True
)

# Create processing pipeline
analysis_chain = (
    sql_optimization_prompt | structured_model
)


def analyze_sql(sql: str) -> SQLAnalysis:
    if not sql.strip():
        raise ValueError("SQL input cannot be empty")

    result = analysis_chain.invoke({
        "sql": sql
    })

    if result['parsing_error'] is not None:
        raise result['parsing_error']
    parsed=result['parsed']
    # Without include_raw, the chain returns a parsed SQLAnalysis
    if parsed is None:
        raise ValueError("Unable to parse SQL analysis response")
    return cast(SQLAnalysis, parsed)


if __name__ == "__main__":
    sql = """
    WITH TEMP AS (
        select emp_id,  emp_salary, 
            DENSE_RANK() OVER (
                PARTITION BY emp_id 
                ORDER BY emp_salary DESC
            ) AS salary_rank
        from
        employee 
    )
    SELECT emp_id from TEMP where salary_rank=2
    """

    result = analyze_sql(sql)

    print("\n--- STRUCTURED SQL ANALYSIS ---")

    print(result.model_dump_json(indent=2))

    print("\n--- TABLES ---")
    print(result.tables)

    print("\n--- COMPLEXITY ---")
    print(result.complexity)
