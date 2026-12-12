from urllib.parse import urlsplit

import pytest
from django.core.management import call_command
from django.urls import reverse

from users.forms import RegisterForm


PASSWORD = "Sample-Coursework-04!"
NEW_PASSWORD = "Another-Sample-42!"


@pytest.fixture
def account(db, django_user_model):
    return django_user_model.objects.create_user(
        username="test-account", email="test@example.com",
        display_name="Test Account", password=PASSWORD,
    )


@pytest.mark.django_db
def test_registration_and_login(client, django_user_model, admin_client):
    url = reverse("users:register")
    data = {
        "username": "registered",
        "display_name": "Новый сотрудник",
        "email": "new@example.com",
        "password1": PASSWORD,
        "password2": PASSWORD,
    }
    registration = client.get(url)
    assert registration.status_code == 200
    assert isinstance(registration.context["form"], RegisterForm)
    invalid = client.post(url, {**data, "email": "invalid"})
    assert "email" in invalid.context["form"].errors
    response = client.post(url, data)
    assert response.url == reverse("users:registered")
    assert client.get(response.url).status_code == 200
    user = django_user_model.objects.get(username="registered")
    assert user.display_name == data["display_name"]
    assert user.password != PASSWORD and user.check_password(PASSWORD)
    admin_list = admin_client.get(reverse("admin:users_user_changelist"), {
        "q": user.username,
    })
    assert user in admin_list.context["cl"].result_list
    login = client.post(reverse("users:login"), {
        "username": user.username, "password": PASSWORD,
    })
    assert login.url == reverse("works:list")
    assert client.get(login.url).status_code == 200


@pytest.mark.parametrize(
    ("use_existing_username", "password1", "password2", "field", "code"),
    [
        (True, PASSWORD, PASSWORD, "username", "unique"),
        (False, PASSWORD, NEW_PASSWORD, "password2", "password_mismatch"),
        (False, "password", "password", "password2", "password_too_common"),
    ],
    ids=["duplicate-username", "password-mismatch", "common-password"],
)
def test_registration_rejects_invalid_credentials(
    client, account, django_user_model, use_existing_username,
    password1, password2, field, code,
):
    username = account.username if use_existing_username else "new-planner"
    response = client.post(reverse("users:register"), {
        "username": username,
        "display_name": "Новый сотрудник",
        "email": "new@example.com",
        "password1": password1,
        "password2": password2,
    })

    assert response.status_code == 200
    errors = response.context["form"].errors.as_data()
    assert code in {error.code for error in errors[field]}
    created = django_user_model.objects.filter(email="new@example.com")
    assert not created.exists()


def test_profile_preserves_username_and_logout_requires_post(client, account):
    client.force_login(account)
    profile = reverse("users:profile")
    assert "username" not in client.get(profile).context["form"].fields
    assert client.post(profile, {
        "username": "other", "display_name": "Обновлённое имя",
        "email": "updated@example.com",
    }).status_code == 302
    account.refresh_from_db()
    assert account.username == "test-account"
    assert (account.display_name, account.email) == (
        "Обновлённое имя", "updated@example.com",
    )
    logout = reverse("users:logout")
    assert client.get(logout).status_code == 405
    assert client.get(profile).status_code == 200
    assert client.post(logout).url == reverse("home")
    assert client.get(profile).status_code == 302


def test_password_change_keeps_current_session(client, account):
    client.force_login(account)
    response = client.post(reverse("users:password_change"), {
        "old_password": PASSWORD, "new_password1": NEW_PASSWORD,
        "new_password2": NEW_PASSWORD,
    })
    assert response.url == reverse("users:password_change_done")
    account.refresh_from_db()
    assert account.check_password(NEW_PASSWORD)
    assert client.get(reverse("users:profile")).status_code == 200


def test_password_reset_sends_usable_link(client, account, mailoutbox):
    answer = client.post(reverse("users:password_reset"), {
        "email": account.email,
    })
    assert answer.url == reverse("users:password_reset_done")
    email, = mailoutbox
    assert email.to == [account.email]
    link = next(line for line in email.body.splitlines()
                if line.startswith("http"))
    path = urlsplit(link).path
    response = client.get(path)
    assert response.status_code == 302
    assert client.get(response.url).context["validlink"]
    answer = client.post(response.url, {
        "new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD,
    })
    assert answer.url == reverse("users:password_reset_complete")
    account.refresh_from_db()
    assert account.check_password(NEW_PASSWORD)
    assert not client.get(path).context["validlink"]


def test_group_permission_controls_workload_details(client, account):
    client.force_login(account)
    url = reverse("works:statistics")
    assert not client.get(url).context["show_workload"]
    call_command("grant_workload_access", account.username)
    assert client.get(url).context["show_workload"]
    assert account.groups.get().name == "Аналитики"


def test_custom_user_appears_in_admin(admin_client):
    url = reverse("admin:users_user_add")
    form = admin_client.get(url).context["adminform"].form
    assert "display_name" in form.fields


def test_profile_displays_role_and_admin_link(client, account, admin_client):
    profile = reverse("users:profile")
    url = reverse("admin:index")
    client.force_login(account)
    ordinary = client.get(profile).content.decode()
    administrator = admin_client.get(profile).content.decode()

    assert "<strong>Обычный пользователь</strong>" in ordinary
    assert f'href="{url}"' not in ordinary
    assert "<strong>Администратор</strong>" in administrator
    assert f'href="{url}"' in administrator
