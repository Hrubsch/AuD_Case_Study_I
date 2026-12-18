from tinydb import Query

from database_connector import database_connector


class User:
    db_connector = database_connector.get_table("users") #liefert Zugriff auf die Tabelle "users" in der Datenbank

    def __init__(self, id: str, name: str, email: str) -> None:
        """Create a user with an ID, name, and email."""
        if len(email.strip()) == 0:
            raise ValueError("Email must not be empty.")

        self.name = name
        self.email = email.strip()
        self.id = id

    def store_data(self) -> None:
        """Save the user, updating an existing record with the same ID."""
        user_query = Query()
        result = self.db_connector.search(user_query.id == self.id) #prüft ob ein Nutzer mit der gleichen ID bereits in der Datenbank existiert
        
        if len(result) > 0: #Wenn ja, wird der bestehende Datensatz aktualisiert, ansonsten wird ein neuer Datensatz erstellt
            self.db_connector.update(
                self.__dict__,
                doc_ids=[result[0].doc_id],
            )
        else:
            self.db_connector.insert(self.__dict__) #wenn nein, wird neuer Datensatz/User erstellt

    def delete(self) -> None:
        """Delete this user from the database."""
        user_query = Query()
        self.db_connector.remove(user_query.id == self.id)

    @classmethod
    def find_all(cls) -> list["User"]:
        """Return all users in the database."""
        return [
            cls(data["id"], data["name"], data["email"])
            for data in cls.db_connector.all()
        ]

    @classmethod
    def find_by_attribute(cls, by_attribute: str, attribute_value: str) -> "User | None":
        """Return the first user matching an attribute, if one exists."""
        user_query = Query()
        result = cls.db_connector.search(
            user_query[by_attribute] == attribute_value
        )

        if len(result) == 0:
            return None

        data = result[0]
        return cls(data["id"], data["name"], data["email"])

    def __str__(self) -> str:
        return f"User {self.id} - {self.name}"

    def __repr__(self) -> str:
        return self.__str__()
