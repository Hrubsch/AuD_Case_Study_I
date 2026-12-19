from typing import Any, ClassVar

from serializable import Serializable


class User(Serializable):
    table_name: ClassVar[str] = "users"
    id_field: ClassVar[str] = "id"

    def __init__(self, id: str, name: str, email: str) -> None:
        if len(email.strip()) == 0:
            raise ValueError("Email must not be empty.")
        super().__init__(id)
        self.name = name
        self.email = email.strip()

    def to_record(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
        }

    @classmethod
    def instantiate_from_dict(cls, data: dict[str, Any]) -> "User":
        return cls(
            id=str(data["id"]),
            name=str(data["name"]),
            email=str(data["email"]),
        )

    def __str__(self) -> str:
        return f"User {self.id} - {self.name}"

    def __repr__(self) -> str:
        return self.__str__()