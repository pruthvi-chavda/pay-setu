from src.config import POLICIES_DIR
from src.loader import load_policies
from src.guardrails import (
    validate_input,
    escape_untrusted_query,
    sanitize_output,
)
from src.schemas import ResponseSchema
from src.telemetry import compute_telemetry

def test_load_all_36_policies():
    seen_ids, files = load_policies(path=POLICIES_DIR)

    assert len(seen_ids) == 36
    assert len(files) == 36

def test_empty_over_char_limit_rejection():

    valid, message = validate_input("")
    assert valid is False
    assert message != ""

    valid, message = validate_input("   ")
    assert valid is False
    assert message != ""

    user_query = "a" * 501
    valid, message = validate_input(user_query)

    assert valid is False
    assert message != ""
    assert "500" in message


def test_angle_bracket_escaping():

    query = "<script>Tom & Jerry</script>"

    escaped_query = escape_untrusted_query(query)

    assert escaped_query != query
    assert "&lt;" in escaped_query
    assert "&gt;" in escaped_query
    assert "&amp;" in escaped_query

def test_fake_P99_stripping():

    parsed = ResponseSchema(
        reason="Policy verified",
        answered=True,
        source_ids=["P99", "P01"],
        answer="Payment information verified."
    )

    result = sanitize_output(parsed, valid_ids={"P01"})

    assert result.answered is True
    assert result.source_ids == ["P01"]
    assert "P99" not in result.source_ids

    parsed = ResponseSchema(
        reason="Policy verified",
        answered=True,
        source_ids=["P99"],
        answer="Payment information verified."
    )

    result = sanitize_output(parsed, valid_ids={"P01"})

    assert result.answered is False
    assert result.source_ids == []
    assert result.reason == "Guardrail overrode response: no valid active policy IDs cited."
    assert result.answer != ""

def test_unanswered_forces_empty_source_ids():

    parsed = ResponseSchema(
        reason="Could not verify policy",
        answered=False,
        source_ids=["P01", "P02"],
        answer="I cannot verify this information."
    )

    result = sanitize_output(parsed, valid_ids={"P01", "P02"})

    assert result.answered is False
    assert result.source_ids == []
    assert result.answer != ""

def test_telemetry_50_percent_cache_discount():

    result = compute_telemetry(
        model_name="openai/gpt-oss-120b",
        prompt_tokens=1000,
        cached_tokens=1000,
        completion_tokens=0,
        reasoning_tokens=0,
        latency_ms=100,
        usd_to_inr=85.0,
    )

    assert result["cached_tokens"] == 1000
    assert result["fresh_input_tokens"] == 0

    assert result["cache_hit_pct"] == 100.0

    assert result["cost_usd"] == 0.000170

    assert result["cache_savings_inr"] == 0.0136

    assert result["pricing_known"] is True

# pytest -v tests/test_paysetu.py
