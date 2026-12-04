import os
import time
import asyncio
from importlib.metadata import version

from dotenv import load_dotenv

load_dotenv()

os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "YES"

from groq import Groq, RateLimitError
from langchain_groq import ChatGroq
from pydantic import BaseModel

from deepeval.models.base_model import DeepEvalBaseLLM
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase

try:
    from deepeval.test_case import SingleTurnParams as TestCaseParams
except ImportError:
    from deepeval.test_case import LLMTestCaseParams as TestCaseParams


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PRIMARY_MODEL = os.getenv("GROQ_PRIMARY_MODEL", "openai/gpt-oss-120b")

FALLBACK_MODEL = os.getenv("GROQ_FALLBACK_MODEL", "openai/gpt-oss-20b")

THRESHOLD = 0.8
MAX_RETRIES = 2


# --------------------------------------------------
# Custom DeepEval Evaluation Model
# --------------------------------------------------


class GroqEvaluationModel(DeepEvalBaseLLM):

    def __init__(self):

        if not os.getenv("GROQ_API_KEY"):
            raise RuntimeError("GROQ_API_KEY is not configured.")

        self.models = {}

        for model_name in dict.fromkeys([PRIMARY_MODEL, FALLBACK_MODEL]):
            self.models[model_name] = ChatGroq(
                model=model_name,
                temperature=0,
                reasoning_effort="low",
                max_tokens=2048,
                max_retries=0,
                timeout=60,
            )

        super().__init__(model_name=PRIMARY_MODEL)

    def load_model(self):
        return self.models[PRIMARY_MODEL]

    def get_model_name(self):
        return f"Groq ({PRIMARY_MODEL})"

    def generate(self, prompt: str, schema: type[BaseModel] = None):

        last_error = None

        for model_name, model in self.models.items():

            for attempt in range(MAX_RETRIES + 1):

                try:

                    if schema is not None:

                        structured_model = model.with_structured_output(
                            schema, method="json_schema"
                        )

                        result = structured_model.invoke(prompt)

                        if isinstance(result, schema):
                            return result

                        return schema.model_validate(result)

                    response = model.invoke(prompt)

                    if not isinstance(response.content, str):
                        raise ValueError("Unexpected response format.")

                    return response.content

                except RateLimitError as error:

                    last_error = error

                    if attempt < MAX_RETRIES:

                        wait_time = 15 * (attempt + 1)

                        print(f"Rate limit reached. " f"Retrying in {wait_time}s...")

                        time.sleep(wait_time)

                except Exception as error:

                    last_error = error
                    break

            print(f"Model unavailable or response invalid: " f"{model_name}")

        raise RuntimeError(
            "All Groq evaluation models failed: " f"{type(last_error).__name__}"
        ) from None

    async def a_generate(self, prompt: str, schema: type[BaseModel] = None):

        return await asyncio.to_thread(self.generate, prompt, schema)


# --------------------------------------------------
# Fixed Evaluation Dataset
# --------------------------------------------------

EVALUATION_DATASET = [
    {
        "id": "TC_001",
        "requirement": ("Users must be able to log in using " "valid credentials."),
        "test_case": (
            "Enter a valid username and password. "
            "Click Login. "
            "Expected: User is successfully authenticated."
        ),
        "expected_pass": True,
    },
    {
        "id": "TC_002",
        "requirement": (
            "Users must not be authenticated " "when invalid credentials are provided."
        ),
        "test_case": (
            "Enter a valid username and incorrect password. "
            "Click Login. "
            "Expected: Authentication is rejected."
        ),
        "expected_pass": True,
    },
    {
        "id": "TC_003",
        "requirement": (
            "FR-15: User sessions must expire " "after 30 minutes of inactivity."
        ),
        "test_case": (
            "Log in successfully and remain inactive "
            "for 60 minutes. "
            "Expected: The session remains active "
            "for the entire 60 minutes."
        ),
        "expected_pass": False,
    },
    {
        "id": "TC_004",
        "requirement": ("Users must log in using " "a username and password."),
        "test_case": (
            "Open the login page and select "
            "fingerprint authentication. "
            "Expected: User logs in using a fingerprint "
            "without entering credentials."
        ),
        "expected_pass": False,
    },
]


# --------------------------------------------------
# Requirement Alignment Metric
# --------------------------------------------------


def create_alignment_metric(model):

    return GEval(
        name="Requirement Alignment",
        evaluation_steps=[
            "Identify the behavior explicitly stated " "in the input requirement.",
            "Compare the test case steps and expected "
            "result against the requirement.",
            "Identify contradictions, incorrect values "
            "and unsupported functionality.",
            "Do not penalize missing details that are "
            "not specified in the requirement.",
            "Assign a score of 8 to 10 for correctly " "aligned test cases.",
            "Assign a score of 0 to 3 when the test "
            "case contradicts the requirement or "
            "introduces unsupported functionality.",
        ],
        evaluation_params=[TestCaseParams.INPUT, TestCaseParams.ACTUAL_OUTPUT],
        model=model,
        threshold=THRESHOLD,
        async_mode=False,
    )


# --------------------------------------------------
# Evaluation Runner
# --------------------------------------------------


def run_evaluation():

    print("\n" + "=" * 60)
    print("AI QA AUTOMATION - DEEPEVAL")
    print("=" * 60)

    print(f"DeepEval version: {version('deepeval')}")
    print(f"Primary model: {PRIMARY_MODEL}")
    print(f"Fallback model: {FALLBACK_MODEL}")
    print(f"Alignment threshold: {THRESHOLD:.0%}")
    print(f"Dataset size: {len(EVALUATION_DATASET)}")

    model = GroqEvaluationModel()

    matched = 0
    errors = 0
    false_positives = 0
    false_negatives = 0
    scores = []

    for item in EVALUATION_DATASET:

        print("\n" + "-" * 60)
        print(f"Test Case: {item['id']}")

        expected = item["expected_pass"]

        print(f"Expected: {'PASS' if expected else 'FAIL'}")

        try:

            metric = create_alignment_metric(model)

            test_case = LLMTestCase(
                input=item["requirement"], actual_output=item["test_case"]
            )

            metric.measure(test_case)

            score = float(metric.score)
            actual = metric.is_successful()

            scores.append(score)

            is_match = actual == expected

            if is_match:
                matched += 1

            elif actual and not expected:
                false_positives += 1

            elif not actual and expected:
                false_negatives += 1

            print(f"Alignment Score: {score:.2%}")
            print(f"Actual: {'PASS' if actual else 'FAIL'}")
            print(f"Reason: {metric.reason}")

            print("Evaluation: " f"{'CORRECT' if is_match else 'INCORRECT'}")

        except Exception as error:

            errors += 1

            print(f"Evaluation error: {type(error).__name__}")

    total = len(EVALUATION_DATASET)
    accuracy = matched / total * 100

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    print(f"Total test cases: {total}")
    print(f"Correct classifications: {matched}")
    print(f"False positives: {false_positives}")
    print(f"False negatives: {false_negatives}")
    print(f"Evaluation errors: {errors}")
    print(f"Classification accuracy: {accuracy:.2f}%")

    if scores:
        print(f"Average alignment score: " f"{sum(scores) / len(scores):.2%}")

    if matched == total and errors == 0:
        print("Evaluation Quality Gate: PASSED")
        return True

    print("Evaluation Quality Gate: FAILED")
    return False


if __name__ == "__main__":
    success = run_evaluation()
    raise SystemExit(0 if success else 1)
