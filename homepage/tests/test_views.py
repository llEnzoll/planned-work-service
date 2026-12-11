from django.urls import reverse


def test_template_layout_and_custom_404(client, settings):
    settings.DEBUG = False
    response = client.get(reverse("home"))
    assert response.context is not None
    assert b"service.css" in response.content
    assert b"calendar.png" in response.content
    response = client.get("/missing/")
    assert response.status_code == 404
    assert "404.html" in [template.name for template in response.templates]
