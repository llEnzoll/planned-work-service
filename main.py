"""Точка запуска сервиса управления плановыми работами."""
from storage import load_works, save_works
from utils import input_int
from works import (
    approve_work,
    add_work,
    change_status,
    check_duration,
    filter_works_by_status,
    find_work,
    get_work_status,
    show_works,
    sort_works_by_date,
)

DATA_FILE = "data/works.json"


def create_new_work(works: list[dict]) -> None:
    """Пользовательский сценарий создания новой плановой работы."""
    name = input("Название работы: ")
    work_date = input("Дата выполнения (ДД.ММ.ГГГГ): ")
    duration = input_int("Продолжительность (часов): ")
    work = add_work(works, name, work_date, duration)
    print(f"Работа создана: {work['name']} (id={work['id']})")
    print(check_duration(duration))


def search_works(works: list[dict]) -> None:
    """Пользовательский сценарий поиска работы по названию."""
    query = input("Введите часть названия для поиска: ")
    show_works(find_work(works, query))


def filter_by_status_menu(works: list[dict]) -> None:
    """Пользовательский сценарий фильтрации работ по статусу."""
    status = input("Статус (Запланирована/Выполняется/Завершена): ")
    show_works(filter_works_by_status(works, status))


def change_status_menu(works: list[dict]) -> None:
    """Пользовательский сценарий изменения статуса работы."""
    work_id = input_int("Введите id работы: ")
    new_status = input("Новый статус: ")
    if change_status(works, work_id, new_status):
        print(get_work_status(new_status))
    else:
        print("Работа с таким id не найдена.")


def approve_work_menu(works: list[dict]) -> None:
    """Пользовательский сценарий согласования работы."""
    work_id = input_int("Введите id работы: ")
    if approve_work(works, work_id):
        print("Работа согласована.")
    else:
        print("Работа с таким id не найдена.")


def print_menu() -> None:
    """Вывести главное меню приложения."""
    print("\n=== Сервис управления плановыми работами ===")
    print("1. Показать все работы")
    print("2. Создать новую работу")
    print("3. Найти работу по названию")
    print("4. Отфильтровать работы по статусу")
    print("5. Показать работы, отсортированные по дате")
    print("6. Изменить статус работы")
    print("7. Согласовать работу")
    print("0. Выход")


def main() -> None:
    """Точка запуска приложения: загрузка данных и главное меню."""
    works = load_works(DATA_FILE)

    while True:
        print_menu()
        choice = input("Выберите действие: ")

        if choice == "1":
            show_works(works)
        elif choice == "2":
            create_new_work(works)
        elif choice == "3":
            search_works(works)
        elif choice == "4":
            filter_by_status_menu(works)
        elif choice == "5":
            show_works(sort_works_by_date(works))
        elif choice == "6":
            change_status_menu(works)
        elif choice == "7":
            approve_work_menu(works)
        elif choice == "0":
            save_works(DATA_FILE, works)
            print("Данные сохранены. До свидания!")
            break
        else:
            print("Неверный выбор, попробуйте снова.")


if __name__ == "__main__":
    main()
