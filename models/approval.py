"""Класс Approval — согласование плановой работы."""


class Approval:
    """Согласование плановой работы.

    Хранит признак согласования и комментарий согласующего.
    """

    def __init__(self, approved: bool = False, comment: str = "") -> None:
        """Создать объект согласования."""
        self.approved = approved
        self.comment = comment

    def approve(self, comment: str = "") -> None:
        """Согласовать работу и сохранить комментарий."""
        self.approved = True
        self.comment = comment

    def reject(self, comment: str = "") -> None:
        """Отклонить согласование работы."""
        self.approved = False
        self.comment = comment

    def __str__(self) -> str:
        """Вернуть строковое представление согласования."""
        if self.approved:
            base = "согласовано"
        else:
            base = "не согласовано"
        if self.comment:
            return f"{base} ({self.comment})"
        return base
