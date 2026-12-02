import os
import tempfile
from pathlib import Path

# Isolate SQLite for the tests before importing the ASHA application.
_tmp = tempfile.TemporaryDirectory()
os.environ["ASHA_DATA_DIR"] = _tmp.name
os.environ["ASHA_APP_SECRET"] = "test-secret-with-more-than-thirty-two-characters"
os.environ["ASHA_ENGINE"] = "offline"

from fastapi.testclient import TestClient
from backend.app.main import app


def test_health_and_capabilities_are_truthful():
    with TestClient(app) as client:
        h = client.get("/api/v1/health")
        assert h.status_code == 200
        assert h.json()["status"] == "ok"
        assert h.headers.get("x-content-type-options") == "nosniff"
        caps = client.get("/api/v1/capabilities").json()
        assert caps["persistent_conversations"]["available"] is True
        assert caps["chat"]["available"] is False
        assert caps["billing"]["available"] is False


def test_chat_persists_conversation_and_messages():
    with TestClient(app) as client:
        response = client.post("/chat/stream", json={"message": "سلام آشا", "category": "general"})
        assert response.status_code == 200
        assert client.cookies.get("asha_visitor") is not None
        assert "HttpOnly" in response.headers.get("set-cookie", "")
        assert "conversation_id" in response.text
        assert "هسته مستقل آشا فعال است" in response.text
        conversations = client.get("/api/v1/conversations").json()["items"]
        assert len(conversations) == 1
        cid = conversations[0]["id"]
        messages = client.get(f"/api/v1/conversations/{cid}/messages").json()["items"]
        assert [x["role"] for x in messages] == ["user", "assistant"]
        assert messages[0]["content"] == "سلام آشا"


def test_guest_isolation_between_clients():
    with TestClient(app) as first, TestClient(app) as second:
        first.post("/api/v1/memories", json={"content": "حافظه خصوصی نشست اول"})
        first_rows = first.get("/api/v1/memories").json()["items"]
        second_rows = second.get("/api/v1/memories").json()["items"]
        assert len(first_rows) == 1
        assert second_rows == []


def test_safe_calculator_and_rejects_code_execution():
    with TestClient(app) as client:
        good = client.post("/api/v1/skills/calculator", json={"expression": "(12 + 8) * 3"})
        assert good.status_code == 200 and good.json()["result"] == 60
        bad = client.post("/api/v1/skills/calculator", json={"expression": "__import__('os').system('whoami')"})
        assert bad.status_code == 422


def test_invalid_origin_rejected_for_writes():
    with TestClient(app) as client:
        response = client.post("/api/v1/memories", headers={"Origin": "https://evil.example"}, json={"content": "x"})
        assert response.status_code == 403


def test_configured_engine_streaming_path(monkeypatch):
    import backend.app.main as module

    class FakeEngine:
        engine_id = "test-local"
        async def stream(self, messages, deep_think=False):
            assert messages[0]["role"] == "system"
            assert deep_think is True
            yield "پاسخ "
            yield "آزمایشی موتور"

    monkeypatch.setattr(module, "resolve_engine", lambda preferred_id=None: FakeEngine())
    with TestClient(app) as client:
        response = client.post("/chat/stream", json={"message": "این تست است", "deep_think": True})
        assert response.status_code == 200
        assert '"content": "پاسخ "' in response.text
        assert '"content": "آزمایشی موتور"' in response.text
        assert '"done": true' in response.text
        rows = client.get("/api/v1/conversations").json()["items"]
        cid = rows[0]["id"]
        messages = client.get(f"/api/v1/conversations/{cid}/messages").json()["items"]
        assert messages[-1]["content"] == "پاسخ آزمایشی موتور"


def test_local_skills_are_executable_and_safe():
    with TestClient(app) as client:
        calc = client.post('/api/v1/skills/calculator', json={'expression':'(12 + 8) * 3'})
        assert calc.status_code == 200 and calc.json()['result'] == 60
        stats = client.post('/api/v1/skills/text_stats/run', json={'args':{'text':'آشا یک هسته مستقل است'}})
        assert stats.status_code == 200 and stats.json()['result']['words'] == 5
        invalid = client.post('/api/v1/skills/json_validate/run', json={'args':{'text':'{bad}'}})
        assert invalid.status_code == 200 and invalid.json()['result']['valid'] is False
        blocked = client.post('/api/v1/skills/calculator/run', json={'args':{'expression':"__import__('os').system('whoami')"}})
        assert blocked.status_code == 422


def test_knowledge_upload_search_and_owner_isolation():
    with TestClient(app) as first, TestClient(app) as second:
        content = 'سند معماری آشا: هسته شناختی، حافظه زنده، مسیریاب تطبیقی و اجرای مهارت مستقل.'
        uploaded = first.post('/api/v1/knowledge/documents', files={'file':('asha-notes.txt', content.encode(), 'text/plain')})
        assert uploaded.status_code == 200, uploaded.text
        results = first.get('/api/v1/knowledge/search', params={'q':'مسیریاب تطبیقی'}).json()['items']
        assert results and results[0]['filename'] == 'asha-notes.txt'
        assert second.get('/api/v1/knowledge/documents').json()['items'] == []
        assert second.get('/api/v1/knowledge/search', params={'q':'مسیریاب تطبیقی'}).json()['items'] == []
        denied = first.post('/api/v1/knowledge/documents', files={'file':('bad.exe', b'no', 'application/octet-stream')})
        assert denied.status_code == 415


def test_export_and_confirmed_delete_controls():
    with TestClient(app) as client:
        client.post('/api/v1/memories', json={'content':'حافظه آزمایشی'})
        client.post('/api/v1/skills/text_stats/run', json={'args':{'text':'رویداد آزمایشی'}})
        plan = client.post('/api/v1/agents/plans', json={'objective':'طرح قابل خروجی','steps':[{'name':'محاسبه','skill_id':'calculator','args':{'expression':'2+2'}}]})
        assert plan.status_code == 200
        exported = client.get('/api/v1/account/export').json()
        assert len(exported['memories']) == 1
        assert len(exported['agent_plans']) == 1
        assert exported['agent_plans'][0]['steps'][0]['skill_id'] == 'calculator'
        assert len(exported['audit_events']) >= 2
        denied = client.delete('/api/v1/account/data')
        assert denied.status_code == 400
        deleted = client.delete('/api/v1/account/data', headers={'X-ASHA-Confirm-Delete':'DELETE-MY-DATA'})
        assert deleted.status_code == 200 and deleted.json()['deleted'] is True
        assert client.get('/api/v1/memories').json()['items'] == []
        assert client.get('/api/v1/agents/plans').json()['items'] == []
        clean_export = client.get('/api/v1/account/export').json()
        assert clean_export['audit_events'] == [] and clean_export['agent_plans'] == []


def test_local_command_router_operates_without_any_model():
    with TestClient(app) as client:
        response = client.post('/chat/stream', json={'message':'/calc 9 * 7'})
        assert response.status_code == 200
        assert 'نتیجه محاسبه: 63' in response.text


def test_engine_catalog_never_exposes_secrets(monkeypatch):
    import backend.app.main as module
    from backend.app.engines.ollama import OllamaEngine
    import backend.app.engines.registry as registry
    monkeypatch.setattr(registry, 'configured_engines', lambda:[OllamaEngine('http://127.0.0.1:11434','local-model')])
    with TestClient(app) as client:
        response=client.get('/api/v1/engines')
        assert response.status_code == 200
        assert response.json()['policy'] == 'local-first'
        assert response.json()['items'][1]['local'] is True
        assert 'api_key' not in response.text.lower()


def test_agent_workflow_requires_approval_and_runs_only_builtin_skills():
    with TestClient(app) as client:
        plan = client.post('/api/v1/agents/plans', json={
            'objective':'محاسبه و تحلیل یک متن',
            'steps':[
                {'name':'محاسبه','skill_id':'calculator','args':{'expression':'6 * 7'}},
                {'name':'تحلیل متن','skill_id':'text_stats','args':{'text':'آشا یک هسته مستقل و توسعه‌پذیر است'}}
            ]
        })
        assert plan.status_code == 200, plan.text
        plan_id = plan.json()['id']
        blocked = client.post(f'/api/v1/agents/plans/{plan_id}/execute')
        assert blocked.status_code == 409
        approved = client.post(f'/api/v1/agents/plans/{plan_id}/approve')
        assert approved.status_code == 200 and approved.json()['status'] == 'approved'
        executed = client.post(f'/api/v1/agents/plans/{plan_id}/execute')
        assert executed.status_code == 200
        assert executed.json()['status'] == 'completed'
        assert executed.json()['results'][0]['result']['result'] == 42
        assert executed.json()['results'][1]['result']['words'] == 7
        repeated = client.post(f'/api/v1/agents/plans/{plan_id}/execute')
        assert repeated.status_code == 409


def test_agent_plan_rejects_unknown_or_arbitrary_tools():
    with TestClient(app) as client:
        response = client.post('/api/v1/agents/plans', json={
            'objective':'اجرای کد دلخواه',
            'steps':[{'name':'اجرای کد','skill_id':'python_shell','args':{'code':'import os'}}]
        })
        assert response.status_code == 422


def test_agent_plans_are_isolated_by_guest_owner():
    with TestClient(app) as first, TestClient(app) as second:
        plan = first.post('/api/v1/agents/plans', json={'objective':'تست','steps':[{'name':'calc','skill_id':'calculator','args':{'expression':'1+1'}}]})
        assert plan.status_code == 200
        assert len(first.get('/api/v1/agents/plans').json()['items']) == 1
        assert second.get('/api/v1/agents/plans').json()['items'] == []


def test_system_resource_profile_is_reported_without_external_dependencies():
    with TestClient(app) as client:
        data = client.get('/api/v1/system/resources').json()
        assert data['profile'] in {'conservative', 'balanced', 'performance'}
        assert data['cpu_cores'] >= 1
        assert data['context_message_limit'] >= 8
        assert data['source'] == 'host-os'


def test_remote_model_hosts_are_blocked_without_explicit_opt_in(monkeypatch):
    import backend.app.engines.registry as registry
    monkeypatch.setenv('ASHA_ENGINE', 'auto')
    monkeypatch.setenv('ASHA_OLLAMA_MODEL', '')
    monkeypatch.setenv('ASHA_COMPAT_MODEL', 'remote-model')
    monkeypatch.setenv('ASHA_BASE_URL', 'https://models.example/v1')
    monkeypatch.setenv('ASHA_API_KEY', 'do-not-expose-this-secret')
    monkeypatch.setenv('ASHA_ALLOW_REMOTE', '0')
    assert registry.configured_engines() == []
    monkeypatch.setenv('ASHA_ALLOW_REMOTE', '1')
    engines = registry.configured_engines()
    assert len(engines) == 1
    assert engines[0].engine_id == 'openai-compatible'
    assert engines[0].public_status()['local'] is False
    assert 'do-not-expose-this-secret' not in str(engines[0].public_status())


def test_unknown_engine_id_is_rejected_without_silent_fallback(monkeypatch):
    import backend.app.main as module
    monkeypatch.setattr(module, "resolve_engine", lambda preferred_id=None: None)
    with TestClient(app) as client:
        unknown = client.post("/chat/stream", json={"message": "سلام", "engine_id": "not-configured"})
        assert unknown.status_code == 422
        offline = client.post("/chat/stream", json={"message": "/calc 5 * 5", "engine_id": "offline-core"})
        assert offline.status_code == 200
        assert "نتیجه محاسبه: 25" in offline.text


def test_v020_serves_the_preserved_web_ui_and_static_assets():
    with TestClient(app) as client:
        home = client.get("/")
        script = client.get("/static/app.js")
        styles = client.get("/static/style.css")
        assert home.status_code == script.status_code == styles.status_code == 200
        assert home.text.startswith("<!DOCTYPE html>")
        assert "میزکار آشا" in home.text
        assert "Gemini 3.6" not in home.text
        assert "openWorkbench" in script.text
        assert ".workbench-panel" in styles.text
        assert client.get("/api/v1/health").json()["version"] == "0.2.0"
