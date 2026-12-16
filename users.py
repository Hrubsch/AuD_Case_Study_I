from tinydb import Query
from database_connector import database_connector

class User:

    db_connector = database_connector.get_table("users")

    def __init__(self, id, name) -> None:
        """Create a new user based on the given name and id"""
        self.name = name
        self.email = email
        self.id = id

    def store_data(self)-> None:
        """Save the user to the database"""
        UserQuery = Query()

        result = self.db_connector.search(
            UserQuery.id==self.id
        )

    if result:
        self.db_connector.update(
            self.__dict__,
            doc_ids=[result[0].doc_id]
        )
    else:
        self.db_connector.insert(self.__dict__)


    def delete(self) -> None:
        """Delete the user from the database"""
        UserQuery = Query()

        self.db_connector.remove(
            UserQuery.id == self.id
        )

    
    @classmethod
    def find_all(cls) -> list:
        """Find all users in the database"""
        return [
            cls(data["id"], data["name"], data["email"])
            for datain cls.db_connector.all()
        ]
        

    @classmethod
    def find_by_attribute(cls, by_attribute : str, attribute_value : str):
        """From the matches in the database, select the user with the given attribute value"""
        UserQuery = Query()

        result = cls.db_connector.search(
            UserQuery[attribute] == value
        )

        if not result:
            return None

        data = result[0]

        return cls(
            data["id"],
            data["name"],
            data["email"]
        )
        pass



    def __str__(self):
        return f"User {self.id} - {self.name}"
    
    def __repr__(self):
        return self.__str__()