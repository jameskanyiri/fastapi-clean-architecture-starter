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


def test_country_api_paginates_and_orders_by_id(tmp_path, monkeypatch):
    app = build_test_app(tmp_path, monkeypatch)

    with TestClient(app) as client:
        for payload in [
            {"name": "Kenya", "country_code": "KE", "currency_code": "KES"},
            {"name": "Uganda", "country_code": "UG", "currency_code": "UGX"},
            {"name": "Tanzania", "country_code": "TZ", "currency_code": "TZS"},
        ]:
            assert client.post("/v1/countries", json=payload).status_code == 201

        response = client.get("/v1/countries?page=2&limit=1")

    assert response.status_code == 200
    body = response.json()
    assert body["data"][0]["name"] == "Uganda"
    assert body["meta"] == {
        "total": 3,
        "total_pages": 3,
        "current_page": 2,
        "page_size": 1,
    }


def test_country_api_normalizes_codes_and_rejects_invalid_payloads(tmp_path, monkeypatch):
    app = build_test_app(tmp_path, monkeypatch)

    with TestClient(app) as client:
        create_response = client.post(
            "/v1/countries",
            json={
                "name": " Kenya ",
                "country_code": "ke",
                "currency_code": "kes",
            },
        )
        invalid_response = client.post(
            "/v1/countries",
            json={
                "name": "",
                "country_code": "K",
                "currency_code": "KENYA",
            },
        )

    assert create_response.status_code == 201
    assert create_response.json()["data"]["country_code"] == "KE"
    assert create_response.json()["data"]["currency_code"] == "KES"
    assert invalid_response.status_code == 422


def test_country_api_returns_domain_error_for_duplicate_country(tmp_path, monkeypatch):
    app = build_test_app(tmp_path, monkeypatch)

    with TestClient(app) as client:
        payload = {"name": "Kenya", "country_code": "KE", "currency_code": "KES"}
        assert client.post("/v1/countries", json=payload).status_code == 201
        duplicate_response = client.post("/v1/countries", json=payload)

    assert duplicate_response.status_code == 400
    body = duplicate_response.json()
    assert body["error"]["code"] == "DUPLICATE_COUNTRY"
