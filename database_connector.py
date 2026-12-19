from pathlib import Path
from tinydb import TinyDB


class DatabaseConnector:
    _instance = None

    def __new__(cls, database_path: str | Path | None = None):
        # Beim ersten Mal bauen wir das Objekt, danach geben wir immer dasselbe zurück.
        if cls._instance is None:
            instance = super().__new__(cls)
            if database_path is None:
                database_path = Path(__file__).resolve().with_name("database.json")
            instance._database = TinyDB(str(database_path))
            cls._instance = instance
        return cls._instance

    def get_table(self, table_name: str):
        return self._database.table(table_name)


database_connector = DatabaseConnector()q
