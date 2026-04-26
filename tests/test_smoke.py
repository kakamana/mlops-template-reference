from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health() -> None:
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_routing_table_default(tmp_path, monkeypatch) -> None:
    import mlops_template.serve as S

    monkeypatch.setattr(S, "ROUTING_PATH", tmp_path / "routing.json")
    monkeypatch.setattr(S, "ROUTING_LOG", tmp_path / "log.parquet")
    table = S.get_routing_table()
    assert table["canary_pct"] == 0
    assert table["stable_version"] == "stable"


def test_canary_routing_deterministic(tmp_path, monkeypatch) -> None:
    import mlops_template.serve as S

    monkeypatch.setattr(S, "ROUTING_PATH", tmp_path / "routing.json")
    monkeypatch.setattr(S, "ROUTING_LOG", tmp_path / "log.parquet")
    S.set_canary("canary_v2", 50)
    a = S.route("cust-abc")
    b = S.route("cust-abc")
    assert a == b


def test_canary_split_close_to_pct(tmp_path, monkeypatch) -> None:
    import mlops_template.serve as S

    monkeypatch.setattr(S, "ROUTING_PATH", tmp_path / "routing.json")
    monkeypatch.setattr(S, "ROUTING_LOG", tmp_path / "log.parquet")
    S.set_canary("canary_v2", 25)
    refs = [f"cust-{i:06d}" for i in range(2_000)]
    canary_share = sum(1 for r in refs if S.route(r) == "canary_v2") / len(refs)
    assert abs(canary_share - 0.25) < 0.05


def test_rollback_zeros_canary(tmp_path, monkeypatch) -> None:
    import mlops_template.serve as S

    monkeypatch.setattr(S, "ROUTING_PATH", tmp_path / "routing.json")
    monkeypatch.setattr(S, "ROUTING_LOG", tmp_path / "log.parquet")
    S.set_canary("canary_v2", 30)
    out = S.rollback()
    table = S.get_routing_table()
    assert table["canary_pct"] == 0
    assert out["rolled_back_to_version"] == table["stable_version"]


def test_rollout_endpoint_validates_pct() -> None:
    r = client.post("/rollout/canary", json={"new_version": "canary", "pct": 200})
    assert r.status_code == 422  # pydantic upper bound
