"""Semantic extractor configuration and JSON shape tests...Hrutik"""

import json

from config.settings import Settings
from src.metadata_schema import Metadata
from src import semantic_extractor


def test_metadata_has_exact_six_fields():
    assert len(Metadata().model_dump()) == 6


def test_disabled_provider_does_not_make_remote_request(monkeypatch):
    monkeypatch.setattr(semantic_extractor, "settings", Settings(provider="none"))
    result = semantic_extractor.SemanticExtractor().extract("A rental agreement.")
    assert result.provider == "none"
    assert result.metadata.agreement_value is None
    assert result.warnings


def test_semantic_result_keeps_diagnostics_outside_metadata(monkeypatch):
    from types import SimpleNamespace

    payload = {
        "agreement_value": "12000",
        "agreement_start_date": "01.04.2008",
        "agreement_end_date": None,
        "renewal_notice_days": None,
        "party_one": "Hanumaiah",
        "party_two": "Vishal Bhardwaj",
        "evidence": {"agreement_value": "monthly rent of Rs 12000"},
        "confidence": {"agreement_value": 0.98},
    }

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(
                    create=lambda **opts: SimpleNamespace(
                        choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))]
                    )
                )
            )

    monkeypatch.setattr(semantic_extractor, "settings", Settings(provider="openai", openai_api_key="test"))
    monkeypatch.setattr(semantic_extractor, "OpenAI", FakeClient)
    result = semantic_extractor.SemanticExtractor().extract("Complete agreement text")
    assert result.metadata.agreement_value == "12000"
    assert len(result.metadata.model_dump()) == 6
    assert result.evidence["agreement_value"] == "monthly rent of Rs 12000"


def test_ollama_uses_local_chat_api_and_json_schema(monkeypatch):
    from types import SimpleNamespace

    payload = {
        "agreement_value": "8000",
        "agreement_start_date": None,
        "agreement_end_date": None,
        "renewal_notice_days": None,
        "party_one": "Owner",
        "party_two": "Tenant",
        "evidence": {"agreement_value": "monthly rent Rs 8000"},
        "confidence": {"agreement_value": 0.9},
    }
    response_body = json.dumps({"message": {"content": json.dumps(payload)}}).encode()

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return response_body

    def fake_urlopen(request, timeout):
        sent = json.loads(request.data)
        assert request.full_url == "http://localhost:11434/api/chat"
        assert sent["format"]["required"][-2:] == ["evidence", "confidence"]
        assert sent["stream"] is False
        assert timeout == 300
        return FakeResponse()

    monkeypatch.setattr(semantic_extractor, "settings", Settings(provider="ollama", ollama_model="test-model"))
    monkeypatch.setattr(semantic_extractor, "urlopen", fake_urlopen)
    result = semantic_extractor.SemanticExtractor().extract("Agreement text")
    assert result.provider == "ollama"
    assert result.metadata.agreement_value == "8000"


def test_confidence_and_evidence_are_limited_to_valid_fields(monkeypatch):
    payload = {
        "agreement_value": "5000",
        "agreement_start_date": None,
        "agreement_end_date": None,
        "renewal_notice_days": None,
        "party_one": None,
        "party_two": None,
        "confidence": {
            "agreement_value": 0.8,
            "party_one": 1.2,
            "unknown": 0.9,
        },
        "evidence": {
            "agreement_value": "rent is 5000",
            "party_one": 42,
            "unknown": "ignored",
        },
    }
    result = semantic_extractor.SemanticExtractor._parse_payload(payload, "test")
    assert result.confidence == {"agreement_value": 0.8}
    assert result.evidence == {"agreement_value": "rent is 5000"}


def test_openai_response_schema_is_strict():
    schema = semantic_extractor._response_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"][-2:] == ["evidence", "confidence"]
    assert schema["properties"]["agreement_value"]["type"] == ["string", "null"]
    assert schema["properties"]["evidence"]["additionalProperties"] is False
