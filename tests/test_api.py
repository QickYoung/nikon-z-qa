"""接入层契约：健康检查与动态设备范围。"""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_index_disables_browser_cache():
    response = client.get("/")
    assert response.status_code == 200
    assert "no-store" in response.headers["cache-control"]


def test_catalog_lists_bodies_and_lenses():
    response = client.get("/catalog")
    assert response.status_code == 200

    catalog = response.json()
    assert {item["model_id"] for item in catalog["bodies"]} == {
        "z50ii",
        "z5ii",
        "z6iii",
        "z8",
        "z9",
    }
    assert len(catalog["lenses"]) == 5
    assert all(item["name"] for item in catalog["bodies"] + catalog["lenses"])
