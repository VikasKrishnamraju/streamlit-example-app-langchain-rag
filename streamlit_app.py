import streamlit as st
from langchain_community.chat_message_histories import StreamlitChatMessageHistory
from litellm_embeddings import LiteLLMEmbeddings

from ensemble import ensemble_retriever_from_docs
from full_chain import create_full_chain, ask_question
from local_loader import load_txt_files

#Deep Eval 
from deepeval import evaluate
from deepeval.metrics import AnswerRelevancyMetric, HallucinationMetric
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

from g_eval import judge

st.set_page_config(page_title="LangChain & Streamlit RAG")
st.title("LangChain & Streamlit RAG")


def show_ui(qa, prompt_to_user="How may I help you?"):
    if "messages" not in st.session_state.keys():
        st.session_state.messages = [{"role": "assistant", "content": prompt_to_user}]

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # User-provided prompt
    if prompt := st.chat_input():
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

    # Generate a new response if last message is not from assistant
    if st.session_state.messages[-1]["role"] != "assistant":
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = ask_question(qa, prompt)
                
                # Evaluate the response using DeepEval manual test_case and metrics
                try:
                    # Get retriever for evaluation
                    retriever = get_retriever()
                    docs = retriever.invoke(prompt)
                    test_case = LLMTestCase(
                        input=prompt,
                        actual_output=response.content,
                        context=[doc.page_content for doc in docs]
                    )

                    metrics = [
                        AnswerRelevancyMetric(),
                        HallucinationMetric()
                    ]
                    results = evaluate(
                        test_cases=[test_case],
                        metrics=metrics
                    )

                    test_result = results.test_results[0]
                    answer_relevancy_score = None
                    hallucination_score = None

                    for metric in test_result.metrics_data:
                        if metric.name.lower() == "answer relevancy":
                            answer_relevancy_score = metric.score
                        elif metric.name.lower() == "hallucination":
                            hallucination_score = metric.score

                    if answer_relevancy_score is not None:
                        st.sidebar.metric("Relevance ↗", f"{answer_relevancy_score:.2f}")
                    if hallucination_score is not None:
                        st.sidebar.metric("Hallucination ↘", f"{hallucination_score:.2f}")

                except Exception as e:
                    st.sidebar.error(f"DeepEval failed: {e}")

                try:
                    judge_output = judge(prompt, docs, response.content)
                    st.sidebar.subheader("LLM-as-a-Judge")
                    st.sidebar.write(judge_output)

                except Exception as e:
                    st.sidebar.error(f"G-Eval failed: {e}")

                st.markdown(response.content)
        message = {"role": "assistant", "content": response.content}
        st.session_state.messages.append(message)


@st.cache_resource
def get_retriever():
    docs = load_txt_files()
    # Use custom LiteLLM embeddings - no API key required, uses internal endpoint
    embeddings = LiteLLMEmbeddings(model="text-embedding-3-small")
    return ensemble_retriever_from_docs(docs, embeddings=embeddings)


def get_chain():
    # No need for API keys since we're using ChatLiteLLM with internal credentials
    ensemble_retriever = get_retriever()
    chain = create_full_chain(ensemble_retriever,
                              chat_memory=StreamlitChatMessageHistory(key="langchain_messages"))
    return chain


def get_secret_or_input(secret_key, secret_name, info_link=None):
    if secret_key in st.secrets:
        st.write("Found %s secret" % secret_key)
        secret_value = st.secrets[secret_key]
    else:
        st.write(f"Please provide your {secret_name}")
        secret_value = st.text_input(secret_name, key=f"input_{secret_key}", type="password")
        if secret_value:
            st.session_state[secret_key] = secret_value
        if info_link:
            st.markdown(f"[Get an {secret_name}]({info_link})")
    return secret_value


def run():
    ready = True 

    if ready:
        chain = get_chain()
        st.subheader("Ask me questions about this week's meal plan")
        show_ui(chain, "What would you like to know?")
    else:
        st.stop()


run()
