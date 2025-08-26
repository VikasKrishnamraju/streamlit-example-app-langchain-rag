import pytest
from deepeval import assert_test
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import AnswerRelevancyMetric, GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams
from deepeval.models import LiteLLMModel
from deepeval.models.base_model import DeepEvalBaseLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from g_eval import get_lite_llm_judge_model
from basic_chain import basic_litellm_chain

llm_model = get_lite_llm_judge_model()

def get_prompt_response_liteLLM(input_text):
    prompt_template = ChatPromptTemplate.from_template(input_text)
    chain = basic_litellm_chain(model=llm_model, prompt=prompt_template) | StrOutputParser()

    # Get actual output by invoking the chain
    actual_output = chain.invoke({"input": input_text})
    print("actual_output:\n", actual_output)
    return actual_output

def test_programming_languages_relevancy():
    input_question = "give me top 10 ai tools - comma separated"
    test_case = LLMTestCase(
        input=input_question,
        actual_output=get_prompt_response_liteLLM(input_question),
        expected_output="Python, C++, Java, C, JavaScript, C#, Go, Visual Basic, Fortran, Perl"
    )
    
    answer_relevancy = AnswerRelevancyMetric(model=llm_model)
    correctness_metric = GEval(
        name="Correctness",
        criteria="Correctness - determine if the actual output is correct according to the expected output.",
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        model=llm_model,
    )

    assert_test(test_case, [answer_relevancy, correctness_metric])