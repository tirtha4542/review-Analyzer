
from langchain_mistralai import ChatMistralAI
from dotenv import load_dotenv
load_dotenv()
llm = ChatMistralAI(
    model="mistral-large-latest",
    temperature=0.3,
)
res = llm.invoke("Hello")
print(res.content)