from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langgraph.config import get_stream_writer

load_dotenv()

llm=ChatOpenAI(model='gpt-4o-mini')

def writer(message):
    stream=get_stream_writer()
    stream(message)