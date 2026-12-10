"""Сохранение и загрузка объектов PlannedWork в формате JSON."""
import json
from pathlib import Path

from models import PlannedWork


def load_works(filename: str) -> list[PlannedWork]:
    """Загрузить список плановых работ из JSON-файла.

    Данные JSON преобразуются в объекты PlannedWork. Если файл
    отсутствует или содержит некорректный JSON, возвращается
    пустой список — программа не завершается аварийно.
    """
    path = Path(filename)
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as file:
            raw_data = json.load(file)
    except json.JSONDecodeError:
        print(
            f"Предупреждение: файл {filename} повреждён, "
            "начинаем с пустого списка работ."
        )
        return []
    return [PlannedWork.from_data(item) for item in raw_data]


def save_works(filename: str, works: list[PlannedWork]) -> None:
    """Сохранить объекты PlannedWork в JSON-файл."""
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw_data = [
        {
            "id": work.id,
            "name": work.name,
            "date": work.date,
            "duration": work.duration,
            "status": work.status,
            "approval": {
                "approved": work.approval.approved,
                "comment": work.approval.comment,
            },
        }
        for work in works
    ]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(raw_data, file, ensure_ascii=False, indent=2)
