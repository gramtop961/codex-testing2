from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app, get_datastore
from backend.app.datastore import DataStore


def override_datastore():
    data_path = Path("/tmp/test-data.json")
    if data_path.exists():
        data_path.unlink()
    return DataStore(data_path)


def test_commission_flow(monkeypatch):
    store = override_datastore()

    def _get_store():
        return store

    app.dependency_overrides[get_datastore] = _get_store
    client = TestClient(app)

    agent_payload = {
        "name": "Jordan Agent",
        "brokerage": "Dream Homes",
        "commission_rate": 3.0,
    }
    response = client.post("/agents", json=agent_payload)
    assert response.status_code == 201
    agent_id = response.json()["id"]

    tx_payload = {
        "property_address": "123 Main St",
        "closing_date": date.today().isoformat(),
        "sale_price": 450000,
        "agent_id": agent_id,
    }
    response = client.post("/transactions", json=tx_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["commission_amount"] == 13500

    summary_resp = client.get("/reports/summary")
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["grand_total_commission"] == 13500
    assert summary["grand_total_sales"] == 450000
    assert summary["totals"][0]["transaction_count"] == 1

    app.dependency_overrides.clear()
