import pytest


@pytest.fixture
def owner(db, django_user_model):
    return django_user_model.objects.create_user(username="planner")


@pytest.fixture
def authenticated_client(client, owner):
    client.force_login(owner)
    return client


@pytest.fixture
def other_owner(db, django_user_model):
    return django_user_model.objects.create_user(username="other-planner")
