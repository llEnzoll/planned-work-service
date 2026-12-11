from django.urls import reverse

from catalogue.models import Work


def test_active_list_and_history_keep_the_same_owner(
    authenticated_client, work, owner, other_owner,
):
    completed = Work.objects.create(
        owner=owner, name="Завершённая", date=work.date, duration=2,
        status=Work.Status.COMPLETED,
    )
    cancelled = Work.objects.create(
        owner=owner, name="Отменённая", date=work.date, duration=2,
        status=Work.Status.CANCELLED,
    )
    Work.objects.create(
        owner=other_owner, name="Чужая отменённая", date=work.date, duration=2,
        status=Work.Status.CANCELLED,
    )
    running = Work.objects.create(
        owner=owner, name="Выполняется", date=work.date, duration=1,
        status=Work.Status.IN_PROGRESS,
    )
    main = reverse("works:list")
    assert list(authenticated_client.get(main).context["works"]) == [
        work, running,
    ]
    assert Work.Status.CANCELLED not in dict(
        authenticated_client.get(main).context["form"].fields["status"].choices
    )
    history_url = reverse("works:history")
    response = authenticated_client.get(history_url)
    assert list(response.context["works"]) == [completed, cancelled]
    assert response.context["page_title"] == "История работ"
    response = authenticated_client.get(history_url, {
        "status": Work.Status.CANCELLED,
    })
    assert list(response.context["works"]) == [cancelled]
    assert b'href="/works/history/"' in response.content
    response = authenticated_client.get(main, {
        "status": Work.Status.CANCELLED,
    })
    assert "status" in response.context["form"].errors
    assert list(response.context["works"]) == [work, running]
    response = authenticated_client.get(cancelled.get_absolute_url())
    assert response.status_code == 200
