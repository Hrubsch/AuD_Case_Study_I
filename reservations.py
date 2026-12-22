from collections import deque
from dataclasses import dataclass
from datetime import date
from typing import Any, ClassVar

from devices import Device
from serializable import Serializable
from users import User


class Reservation(Serializable):
    table_name: ClassVar[str] = "reservations"
    id_field: ClassVar[str] = "id"

    def __init__(
        self,
        id: str,
        user_id: str,
        device_id: int,
        start_date: date,
        end_date: date,
    ) -> None:
        if end_date < start_date:
            raise ValueError("End date must not be before start date.")
        super().__init__(id)
        self.user_id = str(user_id)
        self.device_id = int(device_id)
        self.start_date = start_date
        self.end_date = end_date

    def to_record(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "device_id": self.device_id,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
        }

    @classmethod
    def instantiate_from_dict(cls, data: dict[str, Any]) -> "Reservation":
        return cls(
            id=str(data["id"]),
            user_id=str(data["user_id"]),
            device_id=int(data["device_id"]),
            start_date=date.fromisoformat(str(data["start_date"])),
            end_date=date.fromisoformat(str(data["end_date"])),
        )


@dataclass
class ReservationRequest:
    user_id: str
    device_id: int
    start_date: date
    end_date: date


class ReservationService:
    """Fachlogik für Reservierungen (ohne Streamlit- oder TinyDB-Details im UI)."""

    def __init__(self) -> None:
        # FIFO-Warteschlange pro Gerät (device_id -> deque)
        self._waitlists: dict[int, deque[ReservationRequest]] = {}

    @staticmethod
    def overlaps(
        start_a: date, end_a: date, start_b: date, end_b: date
    ) -> bool:
        return start_a <= end_b and start_b <= end_a

    def list_for_device(self, device_id: int) -> list[Reservation]:
        return [
            r for r in Reservation.find_all() if r.device_id == int(device_id)
        ]

    def has_conflict(
        self,
        device_id: int,
        start_date: date,
        end_date: date,
        ignore_reservation_id: str | None = None,
    ) -> bool:
        for existing in self.list_for_device(device_id):
            if ignore_reservation_id and existing.id == ignore_reservation_id:
                continue
            if self.overlaps(
                start_date, end_date, existing.start_date, existing.end_date
            ):
                return True
        return False

    def create_reservation(
        self,
        user_id: str,
        device_id: int,
        start_date: date,
        end_date: date,
    ) -> Reservation:
        if User.find_by_attribute("id", str(user_id)) is None:
            raise ValueError(f"User '{user_id}' does not exist.")
        if Device.find_by_attribute("inventory_number", int(device_id)) is None:
            raise ValueError(f"Device '{device_id}' does not exist.")
        if self.has_conflict(device_id, start_date, end_date):
            raise ValueError("Reservation overlaps with an existing booking.")

        res_id = f"res-{int(device_id)}-{start_date.isoformat()}-{end_date.isoformat()}"
        reservation = Reservation(
            id=res_id,
            user_id=str(user_id),
            device_id=int(device_id),
            start_date=start_date,
            end_date=end_date,
        )
        reservation.store_data()
        return reservation

    def enqueue_request(
        self, user_id: str, device_id: int, start_date: date, end_date: date
    ) -> None:
        queue = self._waitlists.setdefault(int(device_id), deque())
        queue.append(
            ReservationRequest(
                user_id=str(user_id),
                device_id=int(device_id),
                start_date=start_date,
                end_date=end_date,
            )
        )

    def waitlist_for_device(self, device_id: int) -> list[ReservationRequest]:
        return list(self._waitlists.get(int(device_id), deque()))

    def delete_reservation(self, reservation_id: str) -> bool:
        found = Reservation.find_by_attribute("id", reservation_id)
        if found is None:
            return False
        reservations = found if isinstance(found, list) else [found]
        for reservation in reservations:
            reservation.delete()
        return bool(reservations)