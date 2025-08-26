import os
from basic_chain import get_lite_llm_model, get_lite_llm_judge_model

client = get_lite_llm_judge_model()

def judge(question, context_docs, answer):
    if context_docs:
        combined_context = " ".join([doc.page_content for doc in context_docs])
        context_str = combined_context[:1500]
    else:
        context_str = ""

    prompt = f"""
            Evaluate the quality of this answer given the question and context.
            Provide a brief assessment of relevance, accuracy, and helpfulness.

            Question: {question}
            Context: {context_str}
            Answer: {answer}
        """

    response = client.invoke(prompt)
    return response.content

def simple_prompt(question, context_docs, answer):
    if context_docs:
        combined_context = " ".join([doc.page_content for doc in context_docs])
        context_str = combined_context[:1500]
    else:
        context_str = ""

    prompt = f"""
            Evaluate the quality of this answer given the question and context.
            Provide a brief assessment of relevance, accuracy, and helpfulness.

            Question: {question}
            Context: {context_str}
            Answer: {answer}
        """

    response = client.invoke(prompt)
    return response.content