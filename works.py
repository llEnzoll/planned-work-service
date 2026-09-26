"""Функции для работы с плановыми работами.

Данные работы хранятся в виде словарей в общем списке works:
{
    "id": int,
    "name": str,
    "date": str,        # "ДД.ММ.ГГГГ"
    "duration": int,     # часы
    "status": str,        # "Запланирована" / "Выполняется" / "Завершена"
    "approved": bool,
}
"""
from typing import Optional


def add_work(
    works: list[dict],
    name: str,
    work_date: str,
    duration: int,
) -> dict:
    """Создать новую плановую работу и добавить её в список works.

    Новая работа получает статус "Запланирована" и статус
    согласования False. Идентификатор формируется автоматически.
    """
    new_id = max((work["id"] for work in works), default=0) + 1
    work = {
        "id": new_id,
        "name": name,
        "date": work_date,
        "duration": duration,
        "status": "Запланирована",
        "approved": False,
    }
    works.append(work)
    return work


def find_work(works: list[dict], query: str) -> list[dict]:
    """Найти работы, в названии которых встречается query."""
    query_lower = query.lower()
    return [work for work in works if query_lower in work["name"].lower()]


def find_work_by_id(works: list[dict], work_id: int) -> Optional[dict]:
    """Найти работу по идентификатору. Вернуть None, если не найдена."""
    for work in works:
        if work["id"] == work_id:
            return work
    return None


def filter_works_by_status(works: list[dict], status: str) -> list[dict]:
    """Отобрать работы с указанным статусом."""
    return [work for work in works if work["status"] == status]


def sort_works_by_date(works: list[dict]) -> list[dict]:
    """Вернуть работы, отсортированные по дате выполнения.

    Дата хранится в формате ДД.ММ.ГГГГ, поэтому для корректной
    сортировки строка переставляется в порядок ГГГГ.ММ.ДД.
    """
    def sort_key(work: dict) -> str:
        day, month, year = work["date"].split(".")
        return f"{year}.{month}.{day}"

    return sorted(works, key=sort_key)


def change_status(works: list[dict], work_id: int, new_status: str) -> bool:
    """Изменить статус работы по id. Вернуть True при успехе."""
    work = find_work_by_id(works, work_id)
    if work is None:
        return False
    work["status"] = new_status
    return True


def approve_work(works: list[dict], work_id: int) -> bool:
    """Согласовать работу по id. Вернуть True при успехе."""
    work = find_work_by_id(works, work_id)
    if work is None:
        return False
    work["approved"] = True
    return True


def get_work_status(status: str) -> str:
    """Вернуть текстовое описание статуса плановой работы.

    Функция перенесена из ПР1 без изменений.
    """
    if status == "Запланирована":
        return "Работа запланирована"
    elif status == "Выполняется":
        return "Работа выполняется"
    elif status == "Завершена":
        return "Работа завершена"
    else:
        return "Неизвестный статус"


def check_approval(approved: bool) -> str:
    """Проверить согласование плановой работы.

    Функция перенесена из ПР1 без изменений.
    """
    if approved:
        return "Работа согласована"
    return "Работа не согласована"


def check_duration(duration: int) -> str:
    """Проверить длительность плановой работы.

    Функция перенесена из ПР1 без изменений.
    """
    if duration <= 0:
        return "Ошибка: длительность должна быть больше 0 часов"
    elif duration <= 4:
        return "Продолжительность работы допустима"
    else:
        return "Работа длительная, требуется дополнительное согласование"


def show_works(works: list[dict]) -> None:
    """Вывести список плановых работ в виде таблицы."""
    if not works:
        print("Список работ пуст.")
        return
    for work in works:
        approved_text = "да" if work["approved"] else "нет"
        print(
            f"[{work['id']}] {work['name']} | {work['date']} | "
            f"{work['duration']} ч. | {work['status']} | "
            f"согласовано: {approved_text}"
        )
