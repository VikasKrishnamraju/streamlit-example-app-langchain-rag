import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_community.llms import HuggingFaceHub
from langchain_community.chat_models.huggingface import ChatHuggingFace
from langchain_community.chat_models import ChatLiteLLM

from dotenv import load_dotenv


MISTRAL_ID = "mistralai/Mistral-7B-Instruct-v0.1"
ZEPHYR_ID = "HuggingFaceH4/zephyr-7b-beta"


def get_model(repo_id=ZEPHYR_ID, **kwargs):
    if repo_id == "ChatGPT":
        chat_model = ChatOpenAI(temperature=0, **kwargs)
    else:
        huggingfacehub_api_token = kwargs.get("HUGGINGFACEHUB_API_TOKEN", None)
        if not huggingfacehub_api_token:
            huggingfacehub_api_token = os.environ.get("HUGGINGFACEHUB_API_TOKEN", None)
        os.environ["HF_TOKEN"] = huggingfacehub_api_token

        llm = HuggingFaceHub(
            repo_id=repo_id,
            task="text-generation",
            model_kwargs={
                "max_new_tokens": 512,
                "top_k": 30,
                "temperature": 0.1,
                "repetition_penalty": 1.03,
                "huggingfacehub_api_token": huggingfacehub_api_token,
            })
        chat_model = ChatHuggingFace(llm=llm)
    return chat_model

def basic_litellm_chain(model=None, prompt=None):
    if not model:
        
        model = get_lite_llm_model()
    if not prompt:
        prompt = ChatPromptTemplate.from_template("Tell me the most noteworthy books by the author {author}")

    chain = prompt | model
    return chain

def get_lite_llm_model():
    os.environ["ANTHROPIC_API_KEY"] = ""
    model = ChatLiteLLM(
            model="anthropic/claude-sonnet-4-20250514",  # Provider must be specified
            api_base="https://litellm.int.thomsonreuters.com",  # optional, for custom endpoints
            temperature=0
    )
    return model

def get_lite_llm_judge_model():
    os.environ["OPENAI_API_KEY"] = ""
    model = ChatLiteLLM(
            model="openai/gpt-4",  # Provider must be specified
            api_base="https://litellm.int.thomsonreuters.com",  # optional, for custom endpoints
            temperature=0,
            max_tokens=100
    )
    return model


def basic_chain(model=None, prompt=None):
    if not model:
        model = get_model()
    if not prompt:
        prompt = ChatPromptTemplate.from_template("Tell me the most noteworthy books by the author {author}")

    chain = prompt | model
    return chain


def main():
    load_dotenv()

    prompt = ChatPromptTemplate.from_template("Tell me the most noteworthy books by the author {author}")
    #chain = basic_chain(prompt=prompt) | StrOutputParser()
    chain = basic_litellm_chain(prompt=prompt) | StrOutputParser()

    results = chain.invoke({"author": "William Faulkner"})
    print(results)


if __name__ == '__main__':
    main()

