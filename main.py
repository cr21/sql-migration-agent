from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.messages import  (HumanMessage, AIMessage, SystemMessage)


load_dotenv()
def main():
    print("Hello from sql-migration-agent!")
    message = [
        SystemMessage(content="You're Helpful Assistant which answer the user query, answer in short sentences."),
        HumanMessage(content="Hi I would like to visit Houston on upcoming week what're some must go place to visit")
    ]
    model = ChatOpenAI(model='gpt-4.1-mini',
    temperature=0)
    response=model.invoke(message)
    print(response)


if __name__ == "__main__":
    main()
