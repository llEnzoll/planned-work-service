"""Функции для работы с коллекцией объектов PlannedWork.

Операции, относящиеся непосредственно к одной работе (проверка
длительности, изменение статуса, текстовое описание статуса),
перенесены в методы класса PlannedWork. Здесь остаются функции,
работающие с коллекцией: создание, поиск, фильтрация, сортировка,
вывод.
"""
from typing import Optional

from models import PlannedWork


def add_work(
    works: list[PlannedWork],
    name: str,
    work_date: str,
    duration: int,
) -> PlannedWork:
    """Создать объект PlannedWork и добавить его в коллекцию works."""
    new_id = max((work.id for work in works), default=0) + 1
    work = PlannedWork(new_id, name, work_date, duration)
    works.append(work)
    return work


def find_work(works: list[PlannedWork], query: str) -> list[PlannedWork]:
    """Найти работы, в названии которых встречается query."""
    query_lower = query.lower()
    return [work for work in works if query_lower in work.name.lower()]


def find_work_by_id(
    works: list[PlannedWork],
    work_id: int,
) -> Optional[PlannedWork]:
    """Найти работу по идентификатору. Вернуть None, если не найдена."""
    for work in works:
        if work.id == work_id:
            return work
    return None


def filter_works_by_status(
    works: list[PlannedWork],
    status: str,
) -> list[PlannedWork]:
    """Отобрать работы с указанным статусом."""
    return [work for work in works if work.status == status]


def sort_works_by_date(works: list[PlannedWork]) -> list[PlannedWork]:
    """Вернуть работы, отсортированные по дате выполнения."""
    def sort_key(work: PlannedWork) -> str:
        day, month, year = work.date.split(".")
        return f"{year}.{month}.{day}"

    return sorted(works, key=sort_key)


def show_works(works: list[PlannedWork]) -> None:
    """Вывести список плановых работ."""
    if not works:
        print("Список работ пуст.")
        return
    for work in works:
        print(work)
