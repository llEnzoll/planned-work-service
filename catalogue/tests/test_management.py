from datetime import timedelta

from django.urls import reverse
from django.utils.timezone import localdate

from catalogue.models import Work


def test_management_is_available_from_the_service(admin_client):
    index = reverse("admin:index")
    for name in ("home", "admin:index", "admin:catalogue_work_changelist"):
        response = admin_client.get(reverse(name))
        assert response.status_code == 200
        assert 'aria-label="Основная навигация"' in response.content.decode()
        assert f'href="{index}">Управление</a>' in response.content.decode()


def test_staff_can_manage_status_and_approval_in_a_work_card(
    admin_client, admin_user, work,
):
    work.owner = admin_user
    work.save(update_fields=["owner"])
    url = work.get_absolute_url()
    assert admin_client.get(url).status_code == 200
    assert admin_client.post(url, {
        "action": "status", "status-status": Work.Status.COMPLETED,
    }).url == url
    assert admin_client.post(url, {
        "action": "approval", "approval-approved": "on",
        "approval-comment": "Проверено",
    }).url == url
    work.refresh_from_db()
    assert work.status == Work.Status.COMPLETED
    assert work.approval.approved
    assert work.approval.comment == "Проверено"


def test_owner_cannot_use_staff_actions(authenticated_client, work):
    url = work.get_absolute_url()
    response = authenticated_client.get(url)
    assert b'name="status-status"' not in response.content
    assert authenticated_client.post(url, {
        "action": "status", "status-status": Work.Status.COMPLETED,
    }).status_code == 403
    assert authenticated_client.post(url, {
        "action": "approval", "approval-approved": "on",
    }).status_code == 403
    work.refresh_from_db()
    assert work.status == Work.Status.PLANNED
    assert not hasattr(work, "approval")


def test_staff_without_approval_permission_can_only_change_status(
    client, owner, work,
):
    from django.contrib.auth.models import Permission

    owner.is_staff = True
    owner.save(update_fields=["is_staff"])
    owner.user_permissions.add(Permission.objects.get(
        content_type__app_label="catalogue", codename="change_work",
    ))
    client.force_login(owner)
    url = work.get_absolute_url()
    response = client.get(url)
    assert b'name="status-status"' in response.content
    assert b'name="approval-approved"' not in response.content
    assert client.post(url, {
        "action": "approval", "approval-approved": "on",
    }).status_code == 403


def test_admin_cannot_create_or_move_a_work_into_the_past(admin_client, work):
    yesterday = localdate() - timedelta(days=1)
    data = {
        "name": "Проверка старой даты",
        "date": yesterday.isoformat(),
        "duration": 1,
        "status": Work.Status.PLANNED,
        "approval-TOTAL_FORMS": 0,
        "approval-INITIAL_FORMS": 0,
    }
    add = admin_client.post(reverse("admin:catalogue_work_add"), data)
    assert add.status_code == 200
    assert "date" in add.context["adminform"].form.errors
    assert not Work.objects.filter(name=data["name"]).exists()

    change = reverse("admin:catalogue_work_change", args=[work.pk])
    response = admin_client.post(change, data)
    assert response.status_code == 200
    assert "date" in response.context["adminform"].form.errors
    work.refresh_from_db()
    assert work.date == localdate()


def test_admin_can_update_status_of_existing_past_work(
    admin_client, admin_user, work,
):
    work.owner = admin_user
    work.date = localdate() - timedelta(days=1)
    work.save(update_fields=["owner", "date"])
    response = admin_client.post(work.get_absolute_url(), {
        "action": "status", "status-status": Work.Status.COMPLETED,
    })
    assert response.status_code == 302
    work.refresh_from_db()
    assert work.status == Work.Status.COMPLETED
