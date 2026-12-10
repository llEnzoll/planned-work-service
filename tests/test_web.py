from django.urls import reverse


def test_work_pages(client):
    assert client.get(reverse("home")).status_code == 200
    assert client.get(reverse("works:list")).status_code == 200
    assert client.get(reverse("works:detail", args=[1])).status_code == 200
    url = reverse("works:approval", args=[1])
    assert client.get(url).status_code == 200
    url = reverse("works:detail", args=[9999])
    assert client.get(url).status_code == 404
