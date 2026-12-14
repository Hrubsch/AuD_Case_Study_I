from pathlib import Path

from tinydb import TinyDB


class DatabaseConnector:
    def __init__(self, database_path: str | Path | None = None):
        if database_path is None:
            database_path = Path(__file__).resolve().with_name("database.json")
        self._database = TinyDB(str(database_path))

    def get_table(self, table_name: str):
        return self._database.table(table_name)


database_connector = DatabaseConnector()
