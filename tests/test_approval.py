from models import Approval


def test_default_approval():
    approval = Approval()
    assert approval.approved is False
    assert approval.comment == ""


def test_approve():
    approval = Approval()
    approval.approve("всё в порядке")
    assert approval.approved is True
    assert approval.comment == "всё в порядке"


def test_reject():
    approval = Approval(approved=True, comment="ок")
    approval.reject("нужны доработки")
    assert approval.approved is False
    assert approval.comment == "нужны доработки"


def test_str_representation():
    assert str(Approval()) == "не согласовано"
    assert str(Approval(approved=True)) == "согласовано"
    assert "ок" in str(Approval(approved=True, comment="ок"))
