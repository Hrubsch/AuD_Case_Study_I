from datetime import date, timedelta
from typing import Any

from tinydb import Query

from database_connector import database_connector


class Device:
    db_connector = database_connector.get_table("devices")

    def __init__(
        self,
        device_name: str,
        managed_by_user_id: str,
        inventory_number: int | None = None,
        first_maintenance: date | None = None,
        maintenance_interval_days: int = 90,
        end_of_life: date | None = None,
        maintenance_cost: float = 0.0,
        is_active: bool = True,
    ) -> None:
        self.inventory_number = inventory_number
        self.device_name = device_name
        self.managed_by_user_id = managed_by_user_id
        self.first_maintenance = first_maintenance
        self.maintenance_interval_days = maintenance_interval_days
        self.end_of_life = end_of_life
        self.maintenance_cost = maintenance_cost
        self.is_active = is_active
        self._doc_id: int | None = None

    @classmethod
    def _from_record(cls, data: Any) -> "Device":
        device = cls(
            device_name=data["device_name"],
            managed_by_user_id=data.get("managed_by_user_id", ""),
            inventory_number=data.get("inventory_number"),
            first_maintenance=(
                date.fromisoformat(data["first_maintenance"])
                if data.get("first_maintenance")
                else None
            ),
            maintenance_interval_days=data.get("maintenance_interval_days", 90),
            end_of_life=(
                date.fromisoformat(data["end_of_life"])
                if data.get("end_of_life")
                else None
            ),
            maintenance_cost=data.get("maintenance_cost", 0.0),
            is_active=data.get("is_active", True),
        )
        device._doc_id = data.doc_id
        return device

    def _to_record(self) -> dict[str, Any]:
        return {
            "inventory_number": self.inventory_number,
            "device_name": self.device_name,
            "managed_by_user_id": self.managed_by_user_id,
            "first_maintenance": (
                self.first_maintenance.isoformat()
                if self.first_maintenance
                else None
            ),
            "maintenance_interval_days": self.maintenance_interval_days,
            "end_of_life": self.end_of_life.isoformat() if self.end_of_life else None,
            "maintenance_cost": self.maintenance_cost,
            "is_active": self.is_active,
        }

    @property
    def next_maintenance(self) -> date | None:
        if self.first_maintenance is None or self.maintenance_interval_days < 1:
            return None

        today = date.today()
        if self.first_maintenance >= today:
            next_date = self.first_maintenance
        else:
            elapsed_days = (today - self.first_maintenance).days
            intervals = (
                elapsed_days + self.maintenance_interval_days - 1
            ) // self.maintenance_interval_days
            next_date = self.first_maintenance + timedelta(
                days=intervals * self.maintenance_interval_days
            )

        if self.end_of_life and next_date > self.end_of_life:
            return None
        return next_date

    def store_data(self) -> None:
        record = self._to_record()
        if self._doc_id is not None:
            self.db_connector.update(record, doc_ids=[self._doc_id])
            return

        device_query = Query()
        if self.inventory_number is not None:
            result = self.db_connector.search(
                device_query.inventory_number == self.inventory_number
            )
        else:
            result = self.db_connector.search(
                device_query.device_name == self.device_name
            )

        if result:
            self.db_connector.update(record, doc_ids=[result[0].doc_id])
        else:
            self._doc_id = self.db_connector.insert(record)

    def delete(self) -> None:
        if self._doc_id is not None:
            self.db_connector.remove(doc_ids=[self._doc_id])
            return

        device_query = Query()
        if self.inventory_number is not None:
            self.db_connector.remove(
                device_query.inventory_number == self.inventory_number
            )
        else:
            self.db_connector.remove(device_query.device_name == self.device_name)

    def set_managed_by_user_id(self, managed_by_user_id: str) -> None:
        self.managed_by_user_id = managed_by_user_id

    @classmethod
    def find_by_attribute(
        cls,
        by_attribute: str,
        attribute_value: str | int,
        num_to_return: int = 1,
    ) -> "Device | list[Device] | None":
        device_query = Query()
        result = cls.db_connector.search(
            device_query[by_attribute] == attribute_value
        )
        if not result:
            return None

        devices = [cls._from_record(data) for data in result[:num_to_return]]
        return devices if num_to_return > 1 else devices[0]

    @classmethod
    def find_all(cls) -> list["Device"]:
        return [cls._from_record(data) for data in cls.db_connector.all()]

    def __str__(self) -> str:
        return f"Device {self.inventory_number}: {self.device_name}"

    def __repr__(self) -> str:
        return self.__str__()


if __name__ == "__main__":
    device1 = Device("Device1", "one@mci.edu")
    device2 = Device("Device2", "two@mci.edu")
    device3 = Device("Device3", "two@mci.edu")
    device4 = Device("Device4", "two@mci.edu")
    device1.store_data()
    device2.store_data()
    device3.store_data()
    device4.store_data()
    Device("Device3", "four@mci.edu").store_data()

    loaded_device = Device.find_by_attribute(
        "managed_by_user_id", "two@mci.edu"
    )
    if loaded_device:
        print(f"Loaded Device: {loaded_device}")
    else:
        print("Device not found.")

    print("All devices:")
    for device in Device.find_all():
        print(device)
