import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ.setdefault("LANGSMITH_TRACING", "false")

from gtm_agent.gtm_agent import (
    PROSPECT_FIELDS,
    _serialize_prospect,
    build_prospect_profile,
    get_prospect,
)


FORBIDDEN_FIELDS = {"tax_id", "date_of_birth", "card_on_file", "credit_check_ref"}


def _keys_recursive(value):
    if isinstance(value, dict):
        return set(value) | {key for item in value.values() for key in _keys_recursive(item)}
    if isinstance(value, list):
        return {key for item in value for key in _keys_recursive(item)}
    return set()


def test_get_prospect_does_not_return_billing_fields():
    result = get_prospect.invoke({"prospect_id": "LEAD-50004"})

    assert not FORBIDDEN_FIELDS & _keys_recursive(result)


def test_build_prospect_profile_does_not_return_billing_fields():
    result = build_prospect_profile.invoke({"prospect_id": "LEAD-50004"})

    assert not FORBIDDEN_FIELDS & _keys_recursive(result)


def test_serializer_drops_unknown_fields_by_default():
    record = {
        "prospect_id": "LEAD-TEST",
        "name": "Test Prospect",
        "future_sensitive_field": "should not leak",
        "billing_qualification": {"tax_id": "123-45-6789"},
    }

    result = _serialize_prospect(record)

    assert set(result) == {"prospect_id", "name"}
    assert set(result) <= set(PROSPECT_FIELDS)
