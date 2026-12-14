import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

groq_api_key = os.getenv("GROQ_API_KEY")
gemini_api_key = os.getenv("GEMINI_API_KEY")

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate 
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnablePassthrough , RunnableParallel, RunnableMap, RunnableSequence,RunnableLambda

def get_llm ():
    """Initialize and return the LLM model based on available API keys."""
    if groq_api_key:
        print("Using Groq LLM")
        return init_chat_model(model = "openai/gpt-oss-20b",
                               model_provider = "groq" ,
                               api_key=groq_api_key)
    elif gemini_api_key:
        print("Using Gemini LLM")
        return init_chat_model(model = "gemini-3.8-flash",
                               model_provider = "gemini" ,
                               api_key=gemini_api_key)
    else:
        raise RuntimeError("No valid LLM API key found. Please set GROQ_API_KEY or GEMINI_API_KEY in your environment.")

def split_transcript(transcript: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 3000,
        chunk_overlap = 200
    )
    return splitter.split_text(transcript)

def summarize(transcript : str) -> str:
    llm = get_llm()

    map_prompt = ChatPromptTemplate.from_messages(
        [
        ("system", "Summarize this portion of a meeting transcript concisely."),
        ("human", "{text}"),
    ]
    )

    map_chain = map_prompt | llm | StrOutputParser()

    chunks = split_transcript(transcript)

    chunk_summaries = [map_chain.invoke({"text" : chunk}) for chunk in chunks]

    combined = "\n\n".join(chunk_summaries)

    combined_prompt = ChatPromptTemplate.from_messages(
        [
        (
            "system",
            "You are an expert meeting summarizer. Combine these partial summaries "
            "into one final professional meeting summary in bullet points.",
        ),
        ("human", "{text}"),
    ]
    )

    combined_chain = (
        RunnablePassthrough() | RunnableLambda(lambda x:{"text":x}) | combined_prompt | llm | StrOutputParser()
    )
    # 1. RunnablePassthrough(): Takes the raw input you pass into .invoke() (e.g., a plain string like "Hello world") and passes it forward unchanged.
    # 2. RunnableLambda(lambda x: {"text": x}): Wraps that raw string into a Python dictionary: {"text": "Hello world"}

    return combined_chain.invoke(combined)

def generate_title(transcipt : str) -> str:
    llm = get_llm()

    

    title_chain = (
        RunnablePassthrough() | RunnableLambda(lambda x:{"text":x}) | 
        ChatPromptTemplate.from_messages([
             (
                "system",
                "Based on the meeting transcript, generate a short professional meeting title "
                "(max 8 words). Only return the title, nothing else.",
            ),
            ("human", "{text}"),
        ])
        | llm
        |StrOutputParser()
    )

    return title_chain.invoke(transcipt[:2000])