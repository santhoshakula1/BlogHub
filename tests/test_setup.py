def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200
def test_security_headers_are_present(client):
    response = client.get("/")

    assert response.headers["x-content-type-options"] == "nosniff"
    assert "x-frame-options" in response.headers
    assert "referrer-policy" in response.headers