"""Integration tests for the real FastAPI endpoints."""

from fastapi.testclient import TestClient

from forgeopt_server.main import app

client = TestClient(app)


def test_health_and_instances():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["saved_solutions_available"] == 24

    inst = client.get("/api/v1/instances")
    assert inst.status_code == 200
    ids = [i["id"] for i in inst.json()["instances"]]
    assert "prob_1" in ids


def test_create_plan_and_inject_real_disruption():
    r = client.post("/api/v1/plans", json={"instance_id": "prob_1", "use_saved_solution": True})
    assert r.status_code == 200
    plan = r.json()
    assert plan["feasible"] is True
    assert plan["stage"] == 5
    assert len(plan["blocks"]) == 100

    d = client.post(
        f"/api/v1/plans/{plan['plan_id']}/disruptions",
        json={
            "event_type": "TEMPORAL_SHIFT",
            "policy": "warm_start_alns",
            "block_ids": [0, 1, 2],
            "delay_days": 5,
            "alns_iterations": 8,
        },
    )
    assert d.status_code == 200
    repaired = d.json()
    assert repaired["feasible"] is True
    assert repaired["stage"] == 5
    assert repaired["blast_radius"]["affected_ids"]
    assert repaired["churn"] is not None


def test_benchmarks_and_hidden_results_endpoints():
    b = client.get("/api/v1/benchmarks")
    assert b.status_code == 200
    payload = b.json()
    assert "warm_start_alns" in payload["summary"]
    assert len(payload["scenarios"]) >= 3

    h = client.get("/api/v1/hidden-test-results")
    assert h.status_code == 200
    assert len(h.json()["results"]) >= 6
