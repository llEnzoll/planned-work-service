import argparse
from datetime import datetime
from pathlib import Path

from storage import load_works

from .database import DATABASE, ROOT, SOURCE, connect


def import_json(source: Path, database: Path) -> int:
    if not source.is_file():
        raise FileNotFoundError(source)

    works = load_works(source)
    with connect(database) as connection:
        connection.executescript(
            (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
        )
        for work in works:
            work_date = datetime.strptime(work.date, "%d.%m.%Y").date()
            connection.execute(
                "INSERT INTO statuses (name) VALUES (?) "
                "ON CONFLICT(name) DO NOTHING", (work.status,),
            )
            connection.execute(
                "INSERT INTO works (id, name, date, duration, status_id) "
                "VALUES (?, ?, ?, ?, (SELECT id FROM statuses WHERE name=?)) "
                "ON CONFLICT(id) DO NOTHING",
                (work.id, work.name, work_date.isoformat(), work.duration,
                 work.status),
            )
            connection.execute(
                "INSERT INTO approvals (work_id, approved, comment) "
                "VALUES (?, ?, ?) ON CONFLICT(work_id) DO NOTHING",
                (work.id, work.approval.approved, work.approval.comment),
            )
    return len(works)


def main() -> None:
    parser = argparse.ArgumentParser(description="Перенос работ в SQLite")
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--database", type=Path, default=DATABASE)
    args = parser.parse_args()
    print(f"Обработано записей: {import_json(args.source, args.database)}")


if __name__ == "__main__":
    main()
