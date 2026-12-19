import math
from datetime import date, timedelta

from devices import Device


class MaintenanceService:
    """Calculates maintenance schedules and quarterly costs in O(1) per device."""

    @staticmethod
    def next_maintenance_from(
        first_date: date | None,
        interval_days: int,
        ref_date: date,
        end_of_life: date | None = None,
    ) -> date | None:
        if first_date is None or interval_days <= 0:
            return None

        if ref_date <= first_date:
            next_date = first_date
        else:
            k = math.ceil((ref_date - first_date).days / interval_days)
            next_date = first_date + timedelta(days=k * interval_days)

        if end_of_life is not None and next_date > end_of_life:
            return None
        return next_date

    @classmethod
    def count_in_period(
        cls,
        first_date: date | None,
        interval_days: int,
        start_date: date,
        end_date: date,
        end_of_life: date | None = None,
    ) -> int:
        if first_date is None or interval_days <= 0:
            return 0

        effective_end = (
            min(end_date, end_of_life) if end_of_life is not None else end_date
        )
        if effective_end < start_date:
            return 0

        first_in_period = cls.next_maintenance_from(
            first_date, interval_days, start_date, effective_end
        )
        if first_in_period is None or first_in_period > effective_end:
            return 0

        return (effective_end - first_in_period).days // interval_days + 1

    @staticmethod
    def quarter_bounds(year: int, quarter: int) -> tuple[date, date]:
        if quarter == 1:
            return date(year, 1, 1), date(year, 3, 31)
        if quarter == 2:
            return date(year, 4, 1), date(year, 6, 30)
        if quarter == 3:
            return date(year, 7, 1), date(year, 9, 30)
        if quarter == 4:
            return date(year, 10, 1), date(year, 12, 31)
        raise ValueError("Quarter must be between 1 and 4.")

    def next_maintenance(
        self, device_id: int, ref_date: date | None = None
    ) -> date | None:
        device = Device.find_by_attribute("inventory_number", int(device_id))
        if device is None:
            return None
        reference = ref_date or date.today()
        return self.next_maintenance_from(
            first_date=device.first_maintenance,
            interval_days=device.maintenance_interval_days,
            ref_date=reference,
            end_of_life=device.end_of_life,
        )

    def reschedule_maintenance(self, device_id: int, new_date: date) -> Device:
        """Store a manually rescheduled date as the new reference point."""
        device = Device.find_by_attribute("inventory_number", int(device_id))
        if device is None:
            raise ValueError(f"Device '{device_id}' does not exist.")
        if device.end_of_life is not None and new_date > device.end_of_life:
            raise ValueError("Maintenance date cannot be after end of life.")

        device.first_maintenance = new_date
        device.store_data()
        return device

    def cost_per_quarter(self, year: int, quarter: int) -> float:
        q_start, q_end = self.quarter_bounds(year, quarter)
        total = 0.0
        for device in Device.find_all():
            if not device.is_active:
                continue
            count = self.count_in_period(
                first_date=device.first_maintenance,
                interval_days=device.maintenance_interval_days,
                start_date=q_start,
                end_date=q_end,
                end_of_life=device.end_of_life,
            )
            total += count * float(device.maintenance_cost)
        return total