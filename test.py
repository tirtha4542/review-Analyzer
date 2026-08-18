from langchain_mistralai import ChatMistralAI
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
load_dotenv()

app = FastAPI()
llm = ChatMistralAI(
    model="mistral-large-latest",
    temperature=0.3,
)


class Review(BaseModel):
    text: str


class Analysis(BaseModel):
    label: str
    score: int
    theme: str


structured_llm = llm.with_structured_output(Analysis)


@app.post("/analyze", response_model=Analysis)
def analyze(review: Review):
    prompt = f"""
Analyze the customer review.
label must be positive, negative, or neutral.
score must be a number from 1 (very bad) to 5 (very good).
theme must be one lowercase word for the main topic
(for example: delivery, taste, price, service, quality).

Review: {review.text}
"""
    result = structured_llm.invoke(prompt)
    return result