from django.urls import reverse


def test_work_pages(client):
    assert client.get(reverse("home")).status_code == 200
    assert client.get(reverse("works:list")).status_code == 200
    assert client.get(reverse("works:detail", args=[1])).status_code == 200
    url = reverse("works:approval", args=[1])
    assert client.get(url).status_code == 200
    url = reverse("works:detail", args=[9999])
    assert client.get(url).status_code == 404


def test_template_layout_and_custom_404(client, settings):
    settings.DEBUG = False
    response = client.get(reverse("home"))
    assert response.context is not None
    assert b"service.css" in response.content
    assert b"calendar.png" in response.content
    response = client.get("/missing/")
    assert response.status_code == 404
    assert "404.html" in [template.name for template in response.templates]
