from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.live import serve_frontend


def test_serves_pages_and_assets_but_not_unknown_api_addresses(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("script")
    (tmp_path / "index.html").write_text("the page")
    api = FastAPI()
    serve_frontend(api, tmp_path)
    client = TestClient(api)
    for address in ("/", "/login", "/superadmin/users/5"):
        assert client.get(address).text == "the page"
    assert client.get("/assets/app.js").text == "script"
    assert client.get("/assets/missing.js").status_code == 404
    assert client.get("/api/missing").status_code == 404
