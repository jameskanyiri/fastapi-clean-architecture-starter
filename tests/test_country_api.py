import importlib

from fastapi.testclient import TestClient


def build_test_app(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("AUTO_CREATE_TABLES", "true")

    env_provider = importlib.import_module("app.core.providers.env_config")
    env_provider.get_env_config.cache_clear()

    main = importlib.import_module("app.main")
    return importlib.reload(main).app


def test_health_and_country_crud(tmp_path, monkeypatch):
    app = build_test_app(tmp_path, monkeypatch)

    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}

        create_response = client.post(
            "/v1/countries",
            json={
                "name": "Kenya",
                "country_code": "KE",
                "currency_code": "KES",
            },
        )
        assert create_response.status_code == 201
        country = create_response.json()["data"]
        assert country["id"] == 1
        assert country["name"] == "Kenya"

        list_response = client.get("/v1/countries")
        assert list_response.status_code == 200
        assert list_response.json()["data"][0]["country_code"] == "KE"

        update_response = client.patch(
            "/v1/countries/1",
            json={"name": "Republic of Kenya"},
        )
        assert update_response.status_code == 200
        assert update_response.json()["data"]["name"] == "Republic of Kenya"

        delete_response = client.delete("/v1/countries/1")
        assert delete_response.status_code == 200

        missing_response = client.get("/v1/countries/1")
        assert missing_response.status_code == 404
