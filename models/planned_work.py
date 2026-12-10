"""Класс PlannedWork — плановая работа."""
from typing import Optional

from .approval import Approval


class PlannedWork:
    """Плановая техническая работа.

    Атрибуты:
        id — идентификатор работы;
        name — название работы;
        date — дата выполнения (строка "ДД.ММ.ГГГГ");
        duration — продолжительность в часах;
        status — текущий статус работы;
        approval — объект Approval, связанный с работой.
    """

    def __init__(
        self,
        work_id: int,
        name: str,
        work_date: str,
        duration: int,
        status: str = "Запланирована",
        approval: Optional[Approval] = None,
    ) -> None:
        """Создать объект плановой работы."""
        self.id = work_id
        self.name = name
        self.date = work_date
        self.duration = duration
        self.status = status
        self.approval = approval if approval is not None else Approval()

    def change_status(self, new_status: str) -> None:
        """Изменить статус работы."""
        self.status = new_status

    def get_status_text(self) -> str:
        """Вернуть текстовое описание текущего статуса работы."""
        if self.status == "Запланирована":
            return "Работа запланирована"
        elif self.status == "Выполняется":
            return "Работа выполняется"
        elif self.status == "Завершена":
            return "Работа завершена"
        else:
            return "Неизвестный статус"

    def check_duration(self) -> str:
        """Проверить продолжительность работы."""
        if self.duration <= 0:
            return "Ошибка: длительность должна быть больше 0 часов"
        elif self.duration <= 4:
            return "Продолжительность работы допустима"
        else:
            return (
                "Работа длительная, требуется дополнительное согласование"
            )

    @classmethod
    def from_data(cls, data: dict) -> "PlannedWork":
        """Создать объект PlannedWork из словаря данных (JSON)."""
        approval_data = data.get("approval", {})
        approval = Approval(
            approved=approval_data.get(
                "approved", data.get("approved", False),
            ),
            comment=approval_data.get("comment", ""),
        )
        return cls(
            work_id=data["id"],
            name=data["name"],
            work_date=data["date"],
            duration=data["duration"],
            status=data.get("status", "Запланирована"),
            approval=approval,
        )

    def __str__(self) -> str:
        """Вернуть строковое представление плановой работы."""
        return (
            f"[{self.id}] {self.name} | {self.date} | "
            f"{self.duration} ч. | {self.status} | {self.approval}"
        )
