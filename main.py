from langchain.chat_models import init_chat_model
from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage

from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(model = "llama-3.3-70b-versatile", temperature=0.7)
 
history = [
    SystemMessage(content="You are a helpful AI and you always help to user while talking")
]

print("Welcom type 'quit' to exit")
while True :
    que = input("You :- ").strip()
    if que.lower() == "quit":
        break
    history.append(HumanMessage(que))
    response = llm.invoke(history)
    history.append(AIMessage(response.content))
    print(f"Bot :- {response.content}")