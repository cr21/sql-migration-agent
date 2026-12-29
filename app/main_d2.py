
import os
from typing import Any, cast

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from .schemas import SQLAnalysis
from langchain_core.messages import HumanMessage, SystemMessage
from .prompts import sql_analysis_prompt
load_dotenv()

model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    temperature=0
)

structured_model = model.with_structured_output(SQLAnalysis, include_raw=True)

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
    
    user_prompt = sql_analysis_prompt.invoke(input={'sql':sql})
    # print(f"user_prompt {user_prompt}")
    # include_raw=True returns a dict with "raw", "parsed" and "parsing_error"
    response = cast(dict[str, Any], structured_model.invoke(user_prompt))

    if response["parsing_error"]:
        raise response["parsing_error"]

    analysis = response["parsed"]
    usage = response["raw"].usage_metadata

    print("\n--- SQL ANALYSIS ---")
    print(analysis.model_dump_json(indent=2))
    print("\n--- TOKEN USAGE ---")
    print(f"Input tokens:  {usage['input_tokens']}")
    print(f"Output tokens: {usage['output_tokens']}")
    print(f"Total tokens:  {usage['total_tokens']}")


if __name__ == "__main__":
    sql = get_sql_input()
    analyze_sql(sql)
