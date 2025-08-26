import pytest
from deepeval import assert_test
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

def test_case():
    correctness_metric = GEval(
        name="Correctness",
        criteria="Determine if the 'actual output' is correct based on the 'expected output'.",
        evaluation_params=[LLMTestCaseParams.ACTUAL_OUTPUT, LLMTestCaseParams.EXPECTED_OUTPUT],
        threshold=0.5
    )
    test_case = LLMTestCase(
        input="give me top 10 programming languages - comma separated",
        # Replace this with the actual output from your LLM application
        actual_output = """Based on the latest TIOBE index data from January 2025, here are the top 10 programming languages in comma-separated format:

        Python, C++, Java, C, JavaScript, C#, Go, Visual Basic, Fortran, Perl

        This ranking reflects the current popularity based on the TIOBE Programming Community Index, which considers the most popular programming languages according to various large search engines. Notable changes include C has plummeted in popularity, overtaken by C++ and Java, largely due to its gradual replacement by C++ in many embedded software systems. Currently, Java and C++ are in a tight battle for second place, and PHP has finally left the top ten and has been replaced by Go.""",
        
        expected_output="Python, C++, Java, C, JavaScript, C#, Go, Visual Basic, Fortran, Perl",
        retrieval_context=["I answered your questions about Tintin based on my existing knowledge without using any retrieval tools or external sources"]
    )
    assert_test(test_case, [correctness_metric])