from pathlib import Path

from fastapi.testclient import TestClient

from app.mvp_app import app

CASE = Path(__file__).resolve().parents[2] / "samples" / "golden-set" / "case_01"
client = TestClient(app)


def _files():
    return {
        "manual": ("manual.pdf", (CASE / "manual.pdf").read_bytes(), "application/pdf"),
        "submission": ("submission.pdf", (CASE / "submission.pdf").read_bytes(), "application/pdf"),
        "persona": ("persona.json", (CASE / "persona.json").read_bytes(), "application/json"),
    }


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_grade_mock():
    r = client.post("/grade", files=_files(), data={"provider": "mock"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["result"]["predicted_score"] == 5.0
    assert body["result"]["max_score"] == 10.0
    assert len(body["result"]["breakdown"]) == 3
    assert body["guardrail_problems"] == []
    assert body["metadata"]["page_count"] == 2
    assert body["metadata"]["manual_pages"] == 2


def test_grade_rejects_non_pdf():
    files = _files()
    files["submission"] = ("report.txt", b"hello", "text/plain")
    r = client.post("/grade", files=files, data={"provider": "mock"})
    assert r.status_code == 400


def test_grade_rejects_bad_persona_json():
    files = _files()
    files["persona"] = ("persona.json", b"{not json", "application/json")
    r = client.post("/grade", files=files, data={"provider": "mock"})
    assert r.status_code == 400


def test_grade_unknown_provider():
    r = client.post("/grade", files=_files(), data={"provider": "nope"})
    assert r.status_code == 400
