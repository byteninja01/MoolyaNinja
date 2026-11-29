"""Unit tests for intent extraction, Hindi/Hinglish understanding, budget parsing, and missing constraints."""

from decimal import Decimal
import json
from types import SimpleNamespace
import pytest
from moolya.integrations.gemini.client import GeminiIntentClient
from moolya.schemas.intent import ShoppingIntent


@pytest.fixture
def intent_parser():
    return GeminiIntentClient()


def test_hinglish_phone_intent_extraction(intent_parser):
    """Verify Hinglish example from requirements:

    'Mujhe 25 hazaar ke andar camera aur battery achhe wala phone chahiye, gaming bhi karta hoon.'
    """
    query = "Mujhe 25 hazaar ke andar camera aur battery achhe wala phone chahiye, gaming bhi karta hoon."
    intent, _, _ = intent_parser.extract_intent(query)

    assert intent.category == "smartphone"
    assert intent.budget_max == Decimal("25000")
    assert intent.currency == "INR"
    assert "budget_max" in intent.hard_constraints
    assert intent.language == "hinglish"

    # Verify priority weights
    assert "camera" in intent.priorities
    assert "battery" in intent.priorities
    assert "performance" in intent.priorities
    assert intent.priorities["camera"] > 0
    assert intent.priorities["battery"] > 0
    assert intent.priorities["performance"] > 0
    # Weights sum to approx 1.0
    assert abs(sum(intent.priorities.values()) - 1.0) < 0.05


def test_hindi_intent_extraction(intent_parser):
    """Verify Devanagari Hindi shopping query."""
    query = "मुझे 30000 रुपये के अंदर अच्छा कैमरा फोन चाहिए"
    intent, _, _ = intent_parser.extract_intent(query)

    assert intent.category == "smartphone"
    assert intent.budget_max == Decimal("30000")
    assert intent.language == "hi-IN"
    assert "camera" in intent.priorities


def test_budget_formats_parsing(intent_parser):
    """Verify various Indian numbering and colloquial budget expressions."""
    cases = [
        ("under 20k phone", Decimal("20000")),
        ("laptop under 1.5 lakh", Decimal("150000")),
        ("phone 25 hazaar ke andar", Decimal("25000")),
        ("earbuds under 3000", Decimal("3000")),
    ]

    for q, expected_max in cases:
        intent, _, _ = intent_parser.extract_intent(q)
        assert intent.budget_max == expected_max, f"Failed for query: {q}"


def test_missing_constraints_and_clarification(intent_parser):
    """Verify that ambiguous query flags clarification requirement."""
    query = "kuch achha dikhao"  # 'show me something good' with no category or budget
    intent, _, _ = intent_parser.extract_intent(query)

    assert intent.category == "general"
    assert len(intent.clarification_requirements) > 0


def test_no_hallucinated_preferences(intent_parser):
    """Verify model does not invent preferences not in query."""
    query = "best laptop for students under 50000"
    intent, _, _ = intent_parser.extract_intent(query)

    assert intent.category == "laptop"
    # Should not have camera priority since user never asked for camera
    assert "camera" not in intent.priorities


def test_gemini_structured_json_request_avoids_unsupported_schema():
    """Parse validated JSON without sending Gemini an unsupported dynamic-map schema."""
    expected_intent = GeminiIntentClient()._heuristic_extract("smartphone under 25000")

    class FakeModels:
        config = None

        def generate_content(self, **kwargs):
            self.config = kwargs["config"]
            return SimpleNamespace(
                text=json.dumps(expected_intent.model_dump(mode="json"))
            )

    class FakeClient:
        def __init__(self):
            self.models = FakeModels()

    client = GeminiIntentClient(model_name="test-model")
    fake_client = FakeClient()
    client._client = fake_client

    intent, _, model_used = client.extract_intent("smartphone under 25000")

    assert intent.category == "smartphone"
    assert model_used == "test-model"
    assert fake_client.models.config.response_mime_type == "application/json"
    assert not getattr(fake_client.models.config, "response_schema", None)
