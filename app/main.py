
import json
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langsmith.types import TraceQueryParams
from app.schemas import SQLAnalysis
from app.prompts import sql_analysis_prompt, sql_optimization_prompt
from typing import Any

load_dotenv()

model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0
)

# Bind structured output schema
analysis_model = model.with_structured_output(
    SQLAnalysis,
    include_raw=True
)

optimization_model = model.with_structured_output(SQLAnalysis, include_raw=True)

# Create processing pipeline
analysis_chain = (
    sql_analysis_prompt | analysis_model
)

optimization_chain = (
    sql_optimization_prompt | optimization_model
)

# Validate input using normal Python
def validate_sql(data: dict) -> dict:
    sql = data.get("sql")

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL input cannot be empty")

    return {"sql": sql.strip()}

parallel_chain = RunnableParallel(analysis=analysis_chain,
optimization=optimization_chain)


# Format combined results
def format_results(results: dict) -> dict:
    print(results)
    return {
        "analysis": results["analysis"]['parsed'].model_dump(),
        "optimization": results["optimization"]['parsed'].model_dump()
    }

# def analyze_sql(sql: str) -> SQLAnalysis:
#     if not sql.strip():
#         raise ValueError("SQL input cannot be empty")

#     result = analysis_chain.invoke({
#         "sql": sql
#     })

#     if result['parsing_error'] is not None:
#         raise result['parsing_error']
#     parsed=result['parsed']
#     # Without include_raw, the chain returns a parsed SQLAnalysis
#     if parsed is None:
#         raise ValueError("Unable to parse SQL analysis response")
#     return cast(SQLAnalysis, parsed)


migration_analysis_pipeline = (
    RunnableLambda(validate_sql)
    | parallel_chain
    | RunnableLambda(format_results)
)


def analyze_sql(sql: str) -> dict[str, Any]:
    return migration_analysis_pipeline.invoke({
        "sql": sql
    })

def analyze_batch(l_sql:list[str]):
    return migration_analysis_pipeline.batch(
        inputs=[{"sql":s} for s in l_sql],
        return_exceptions=True,
        config={"max_concurrency":2}
    )

    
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

    sql2 = """
    select * from employees
    """

    # result = analyze_sql(sql)
    results = analyze_batch([sql,sql2])
    for result in results:
        print(result)
