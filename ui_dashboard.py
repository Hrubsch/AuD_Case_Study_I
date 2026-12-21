from datetime import date, timedelta

import streamlit as st

from devices import Device
from maintenance_service import MaintenanceService
from reservations import Reservation
from users import User


def render_dashboard_page() -> None:
    maintenance_service: MaintenanceService = st.session_state[
        "maintenance_service"
    ]

    today = date.today()
    devices = Device.find_all()
    users = User.find_all()
    reservations = Reservation.find_all()

    # Hilfsdaten berechnen
    active_devices = [d for d in devices if d.is_active]

    active_reservations = [
        r for r in reservations
        if r.start_date <= today <= r.end_date
    ]

    # Wartungstermine aller aktiven Geräte
    maintenance_schedule = []

    for device in active_devices:
        if device.inventory_number is None:
            continue
        next_date = maintenance_service.next_maintenance(
            device.inventory_number, ref_date=today
        )

        if next_date is not None:
            maintenance_schedule.append({
                "Gerät": device.device_name,
                "Inventarnummer": device.inventory_number,
                "Wartungstermin": next_date,
                "Wartungskosten": device.maintenance_cost
            })

    maintenance_schedule.sort(key=lambda x: x["Wartungstermin"])

    # Wartungen innerhalb der nächsten 30 Tage
    maintenance_30_days = [
        m for m in maintenance_schedule
        if today <= m["Wartungstermin"] <= today + timedelta(days=30)
    ]

    # Aktuelles Quartal
    current_quarter = (today.month - 1) // 3 + 1

    current_quarter_cost = maintenance_service.cost_per_quarter(
        today.year,
        current_quarter
    )

    st.title("Dashboard")

    st.write(
        f"Willkommen im Gerätemanagement. "
        f"Heute ist der {today.strftime('%d.%m.%Y')}."
    )

    st.divider()

    st.subheader("Übersicht")

    col1, col2, col3 = st.columns(3)

    col1.metric("Geräte gesamt",len(devices),
        help="Anzahl aller registrierten Geräte."
    )

    col2.metric("Aktive Geräte", len(active_devices),
        help="Geräte, die aktuell als aktiv markiert sind."
    )
    col3.metric("Registrierte Nutzer", len(users),
        help="Anzahl aller registrierten Nutzer."
    )

    col4, col5, col6 = st.columns(3)

    col4.metric("Aktuelle Reservierungen", len(active_reservations),
        help="Anzahl der Geräte, die aktuell reserviert sind."
    )

    col5.metric(
        "Wartungen in 30 Tagen",
        len(maintenance_30_days),
        help="Anzahl der Wartungen, die innerhalb der nächsten 30 Tage stattfinden."
    )

    col6.metric(
        f"Wartungskosten Q{current_quarter}/{today.year}",
        f"{current_quarter_cost:.2f} €",
        help="Gesamtkosten für Wartungen im aktuellen Quartal."
    )

    st.divider()
