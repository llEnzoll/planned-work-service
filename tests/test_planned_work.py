from models import PlannedWork
from works import (
    add_work,
    filter_works_by_status,
    find_work,
    sort_works_by_date,
)


def test_work_creation():
    work = PlannedWork(1, "ТО сервера", "20.09.2026", 3)
    assert work.id == 1
    assert work.name == "ТО сервера"
    assert work.duration == 3
    assert work.status == "Запланирована"
    assert work.approval.approved is False


def test_check_duration():
    assert PlannedWork(1, "A", "20.09.2026", 0).check_duration().startswith(
        "Ошибка"
    )
    assert (
        PlannedWork(1, "A", "20.09.2026", 3).check_duration()
        == "Продолжительность работы допустима"
    )
    assert "дополнительное" in PlannedWork(
        1, "A", "20.09.2026", 6
    ).check_duration()


def test_change_status():
    work = PlannedWork(1, "ТО сервера", "20.09.2026", 3)
    work.change_status("Выполняется")
    assert work.status == "Выполняется"
    assert work.get_status_text() == "Работа выполняется"


def test_from_data_roundtrip():
    data = {
        "id": 5,
        "name": "Замена кабеля",
        "date": "01.10.2026",
        "duration": 2,
        "status": "Завершена",
        "approval": {"approved": True, "comment": "ок"},
    }
    work = PlannedWork.from_data(data)
    assert work.id == 5
    assert work.approval.approved is True
    assert work.approval.comment == "ок"


def test_add_work():
    works = []
    work = add_work(works, "ТО сервера", "20.09.2026", 3)
    assert len(works) == 1
    assert isinstance(work, PlannedWork)


def test_find_work():
    works = []
    add_work(works, "ТО сервера", "20.09.2026", 3)
    found = find_work(works, "сервера")
    assert len(found) == 1


def test_filter_by_status():
    works = []
    work1 = add_work(works, "Работа 1", "20.09.2026", 2)
    add_work(works, "Работа 2", "21.09.2026", 2)
    work1.change_status("Завершена")
    result = filter_works_by_status(works, "Завершена")
    assert len(result) == 1


def test_sort_by_date():
    works = []
    add_work(works, "Работа A", "25.09.2026", 1)
    add_work(works, "Работа B", "20.09.2026", 1)
    sorted_works = sort_works_by_date(works)
    assert sorted_works[0].name == "Работа B"
