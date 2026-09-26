from works import (
    add_work,
    approve_work,
    change_status,
    check_approval,
    check_duration,
    filter_works_by_status,
    find_work,
    get_work_status,
    sort_works_by_date,
)


def test_add_work():
    works = []
    work = add_work(works, "ТО сервера", "20.09.2026", 3)
    assert len(works) == 1
    assert work["status"] == "Запланирована"
    assert work["approved"] is False


def test_find_work():
    works = []
    add_work(works, "ТО сервера", "20.09.2026", 3)
    found = find_work(works, "сервера")
    assert len(found) == 1


def test_change_status():
    works = []
    add_work(works, "ТО сервера", "20.09.2026", 3)
    assert change_status(works, 1, "Выполняется")
    assert works[0]["status"] == "Выполняется"


def test_change_status_not_found():
    works = []
    add_work(works, "ТО сервера", "20.09.2026", 3)
    assert not change_status(works, 99, "Выполняется")


def test_approve_work():
    works = []
    add_work(works, "ТО сервера", "20.09.2026", 3)
    assert approve_work(works, 1)
    assert works[0]["approved"] is True


def test_filter_by_status():
    works = []
    add_work(works, "Работа 1", "20.09.2026", 2)
    add_work(works, "Работа 2", "21.09.2026", 2)
    change_status(works, 2, "Завершена")
    result = filter_works_by_status(works, "Завершена")
    assert len(result) == 1


def test_sort_by_date():
    works = []
    add_work(works, "Работа A", "25.09.2026", 1)
    add_work(works, "Работа B", "20.09.2026", 1)
    sorted_works = sort_works_by_date(works)
    assert sorted_works[0]["name"] == "Работа B"


def test_check_duration():
    assert check_duration(0).startswith("Ошибка")
    assert check_duration(3) == "Продолжительность работы допустима"
    assert "дополнительное" in check_duration(6)


def test_check_approval():
    assert check_approval(True) == "Работа согласована"
    assert check_approval(False) == "Работа не согласована"


def test_get_work_status():
    assert get_work_status("Запланирована") == "Работа запланирована"
    assert get_work_status("что-то") == "Неизвестный статус"
