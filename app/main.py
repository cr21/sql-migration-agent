
import os
from typing import Any

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.runnables import (
    RunnableLambda,
    RunnableParallel,
)

from app.schemas import SQLAnalysis, SQLOptimization
from app.prompts import (
    sql_analysis_prompt,
    sql_optimization_prompt,
)

load_dotenv()

model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0
)

# Structured output models
analysis_model = model.with_structured_output(
    SQLAnalysis,
    include_raw=True
)

optimization_model = model.with_structured_output(
    SQLOptimization,
    include_raw=True
)

# Individual chains
analysis_chain = sql_analysis_prompt | analysis_model

optimization_chain = (
    sql_optimization_prompt | optimization_model
)


# Step 1: Validate SQL input
def validate_sql(data: dict) -> dict:
    sql = data.get("sql")

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL input cannot be empty")

    return {"sql": sql.strip()}


# Step 2: Execute independent tasks in parallel
parallel_chain = RunnableParallel(
    analysis=analysis_chain,
    optimization=optimization_chain
)


# Step 3: Extract successfully parsed results
def extract_parsed(result: dict):
    if result["parsing_error"] is not None:
        raise result["parsing_error"]

    parsed = result["parsed"]

    if parsed is None:
        raise ValueError("Structured output parsing failed")

    return parsed


# Step 4: Format combined results
def format_results(results: dict) -> dict:
    analysis = extract_parsed(results["analysis"])
    optimization = extract_parsed(results["optimization"])

    return {
        "analysis": analysis.model_dump(),
        "optimization": optimization.model_dump()
    }


# Step 5: Compose complete pipeline
migration_analysis_pipeline = (
    RunnableLambda(validate_sql)
    | parallel_chain
    | RunnableLambda(format_results)
)


def analyze_sql(sql: str) -> dict[str, Any]:
    return migration_analysis_pipeline.invoke({
        "sql": sql
    })


def analyze_batch(sql_list: list[str]):
    return migration_analysis_pipeline.batch(
        inputs=[{"sql": sql} for sql in sql_list],
        return_exceptions=True,
        config={"max_concurrency": 2}
    )


if __name__ == "__main__":

    sql1 = """
    WITH TEMP AS (
        SELECT emp_id, emp_salary,
               DENSE_RANK() OVER (
                   PARTITION BY emp_id
                   ORDER BY emp_salary DESC
               ) AS salary_rank
        FROM employee
    )
    SELECT emp_id
    FROM TEMP
    WHERE salary_rank = 2
    """

    sql2 = """
    SELECT *
    FROM employees
    """

    results = analyze_batch([sql1, sql2])

    for index, result in enumerate(results, start=1):
        print(f"\n--- SQL {index} ---")

        if isinstance(result, Exception):
            print(f"Processing failed: {result}")
            continue

        print("\nSQL ANALYSIS:")
        print(result["analysis"])

        print("\nSQL OPTIMIZATION:")
        print(result["optimization"])
