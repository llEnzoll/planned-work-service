"""Функции сохранения и загрузки данных сервиса в формате JSON."""
import json
from pathlib import Path


def load_works(filename: str) -> list[dict]:
    """Загрузить список плановых работ из JSON-файла.

    Если файл отсутствует или содержит некорректный JSON,
    возвращается пустой список — программа не завершается аварийно.
    """
    path = Path(filename)
    if not path.exists():
        return []
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        print(
            f"Предупреждение: файл {filename} повреждён, "
            "начинаем с пустого списка работ."
        )
        return []


def save_works(filename: str, works: list[dict]) -> None:
    """Сохранить список плановых работ в JSON-файл."""
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(works, file, ensure_ascii=False, indent=2)
