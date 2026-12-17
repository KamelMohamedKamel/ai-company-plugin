from fastapi.testclient import TestClient


def test_home_renders(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "<h1" in response.text
    assert 'data-verify-unit="ContactForm"' in response.text


def test_form_post_redirects_then_confirms(client: TestClient) -> None:
    data = {"name": "Ada", "email": "ada@example.com", "message": "Plain HTML form works."}
    response = client.post("/contact", data=data, follow_redirects=False)
    assert response.status_code == 303
    page = client.get(response.headers["location"].split("#")[0])
    assert 'data-verify-state="sent"' in page.text


def test_form_errors_keep_input(client: TestClient) -> None:
    data = {"name": "Ada", "email": "bad", "message": "short"}
    response = client.post("/contact", data=data)
    assert response.status_code == 422
    assert 'value="Ada"' in response.text
    assert 'aria-invalid="true"' in response.text


def test_static_assets_served(client: TestClient) -> None:
    assert client.get("/static/css/tokens.css").status_code == 200
    assert client.get("/static/js/main.js").status_code == 200
