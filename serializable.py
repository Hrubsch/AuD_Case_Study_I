from abc import ABC, abstractmethod
from typing import Any, ClassVar, TypeVar

from tinydb import Query
from tinydb.table import Table

from database_connector import database_connector

T = TypeVar("T", bound="Serializable")


class Serializable(ABC):
    """Gemeinsame Speicher-Vorlage für alle Klassen, die in TinyDB landen."""

    table_name: ClassVar[str] = ""
    id_field: ClassVar[str] = "id"

    def __init__(self, obj_id: Any) -> None:
        self.id = obj_id
        self._doc_id: int | None = None

    @classmethod
    def db_table(cls) -> Table:
        if not cls.table_name:
            raise ValueError(f"{cls.__name__} braucht einen table_name.")
        return database_connector.get_table(cls.table_name)

    @abstractmethod
    def to_record(self) -> dict[str, Any]:
        """Wandelt das Objekt in ein einfaches Dictionary für TinyDB um."""

    @classmethod
    @abstractmethod
    def instantiate_from_dict(cls: type[T], data: dict[str, Any]) -> T:
        """Baut aus einem Datenbank-Eintrag wieder ein Objekt zusammen."""

    def store_data(self) -> None:
        table = self.db_table()
        record = self.to_record()

        if self._doc_id is not None:
            table.update(record, doc_ids=[self._doc_id])
            return

        query = Query()
        matches = table.search(query[self.id_field] == getattr(self, self.id_field))
        if matches:
            doc_id = matches[0].doc_id
            table.update(record, doc_ids=[doc_id])
            self._doc_id = doc_id
        else:
            self._doc_id = table.insert(record)

    def delete(self) -> None:
        table = self.db_table()
        if self._doc_id is not None:
            table.remove(doc_ids=[self._doc_id])
            self._doc_id = None
            return

        query = Query()
        table.remove(query[self.id_field] == getattr(self, self.id_field))

    @classmethod
    def find_all(cls: type[T]) -> list[T]:
        table = cls.db_table()
        objects: list[T] = []
        for row in table.all():
            obj = cls.instantiate_from_dict(dict(row))
            obj._doc_id = row.doc_id
            objects.append(obj)
        return objects

    @classmethod
    def find_by_attribute(cls: type[T], attribute: str, value: Any) -> T | None:
        table = cls.db_table()
        query = Query()
        matches = table.search(query[attribute] == value)
        if not matches:
            return None
        row = matches[0]
        obj = cls.instantiate_from_dict(dict(row))
        obj._doc_id = row.doc_id
        return obj