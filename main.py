from datetime import date

import streamlit as st

from devices import Device
from maintenance_service import MaintenanceService
from reservations import ReservationService
from ui_device import render_device_page
from ui_user import render_user_page

# Seiteneinstellungen (muss vor main_session_state stehen)
st.set_page_config(
    page_title="Gerätemanagement",
    layout="wide",
)

import main_session_state  # noqa: E402

reservation_service: ReservationService = st.session_state["reservation_service"]
maintenance_service: MaintenanceService = st.session_state["maintenance_service"]

# Navigation
st.sidebar.title("Gerätemanagement")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Geräteverwaltung",
        "Nutzerverwaltung",
        "Reservierungen",
        "Wartung",
    ],
)

# Seiten anzeigen
if page == "Dashboard":
    st.title("Dashboard")
    st.write("Willkommen im Gerätemanagement.")

elif page == "Geräteverwaltung":
    render_device_page()

elif page == "Nutzerverwaltung":
    render_user_page()

elif page == "Reservierungen":
    st.title("Reservierungen")
    devices = Device.find_all()
    if not devices:
        st.info("Noch keine Geräte in der Datenbank vorhanden.")
    else:
        device_map = {
            f"{d.inventory_number} – {getattr(d, 'name', 'Gerät')}": d.inventory_number
            for d in devices
        }
        selected_label = st.selectbox("Gerät", list(device_map.keys()))
        selected_device_id = int(device_map[selected_label])

        col1, col2 = st.columns(2)
        start_date = col1.date_input("Startdatum", value=date.today())
        end_date = col2.date_input("Enddatum", value=date.today())
        user_id = st.text_input("Nutzer-ID")

        if st.button("Verfügbarkeit prüfen"):
            conflict = reservation_service.has_conflict(
                selected_device_id, start_date, end_date
            )
            if conflict:
                st.warning("Zeitraum ist bereits belegt.")
            else:
                st.success("Zeitraum ist frei.")

        if st.button("Reservierung anlegen"):
            try:
                res = reservation_service.create_reservation(
                    user_id=user_id,
                    device_id=selected_device_id,
                    start_date=start_date,
                    end_date=end_date,
                )
                st.success(f"Reservierung gespeichert ({res.id}).")
            except ValueError as exc:
                st.error(str(exc))

        st.subheader("Bestehende Reservierungen")
        existing = reservation_service.list_for_device(selected_device_id)
        if existing:
            st.dataframe(
                [
                    {
                        "ID": r.id,
                        "Nutzer": r.user_id,
                        "Von": r.start_date.isoformat(),
                        "Bis": r.end_date.isoformat(),
                    }
                    for r in existing
                ],
                use_container_width=True,
            )
        else:
            st.caption("Keine Reservierungen für dieses Gerät.")

elif page == "Wartung":
    st.title("Wartung & Quartalskosten")
    col1, col2 = st.columns(2)
    year = col1.number_input("Jahr", min_value=2020, max_value=2100, value=2027, step=1)
    quarter = col2.selectbox("Quartal", options=[1, 2, 3, 4], index=0)

    total_cost = maintenance_service.cost_per_quarter(int(year), int(quarter))
    st.metric(f"Quartalskosten Q{quarter}/{year}", f"{total_cost:.2f} €")