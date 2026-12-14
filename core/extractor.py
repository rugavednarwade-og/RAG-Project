# Actionableitems , decision , questions 
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

groq_api_key = os.getenv("GROQ_API_KEY")    
gemini_api_key = os.getenv("GEMINI_API_KEY")

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableParallel, RunnableMap, RunnableSequence, RunnableLambda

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

def build_chain(system_promt:str) :
    llm = get_llm()

    return (RunnablePassthrough() | RunnableLambda(lambda x: {"text": x}) |
            ChatPromptTemplate.from_messages(
                [
                    ("system", system_promt),
                    ("human", "{text}"),
                ]
            ) | llm | StrOutputParser()
            )

def extract_action_item (transcript: str) -> str:
    system_prompt = (
         "You are an expert meeting analyst. From the meeting transcript, "
        "extract all action items. For each provide:\n"
        "- Task description\n"
        "- Owner (who is responsible)\n"
        "- Deadline (if mentioned, else write 'Not specified')\n\n"
        "Format as a numbered list. If none found say 'No action items found.'"
    )
    chain = build_chain(system_prompt)
    return chain.invoke(transcript)

def extract_key_decisions(transcript: str) -> str:
    chain = build_chain(
        "You are an expert meeting analyst. From the meeting transcript, "
        "extract all key decisions made. Format as a numbered list. "
        "If none found say 'No key decisions found.'"
    )
    return chain.invoke(transcript)


def extract_questions(transcript: str) -> str:
    chain = build_chain(
        "From the meeting transcript, extract all unresolved questions "
        "or topics needing follow-up. Format as a numbered list. "
        "If none found say 'No open questions found.'"
    )
    return chain.invoke(transcript)