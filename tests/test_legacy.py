from models import PlannedWork


def test_pr2_approval_survives_import():
    work = PlannedWork.from_data(dict(
        id=1, name="Обновление", date="20.09.2026",
        duration=3, approved=True,
    ))
    assert work.approval.approved is True
