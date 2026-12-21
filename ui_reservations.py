from datetime import date

import streamlit as st

from reservations import ReservationService
from devices import Device



def render_reservation_page() -> None:
    
    reservation_service: ReservationService = st.session_state["reservation_service"]
    st.title("Reservierungen")
    devices = Device.find_all()
    if not devices:
        st.info("Noch keine Geräte in der Datenbank vorhanden.")
    else:
        device_map = {
            f"{d.inventory_number} – {d.device_name}": d.inventory_number
            for d in devices
            if d.inventory_number is not None
        }
        if not device_map:
            st.info("Noch keine Geräte mit Inventarnummer vorhanden.")
            return
        selected_label = st.selectbox("Gerät", list(device_map.keys()))
        selected_device_id = int(device_map[selected_label])

        col1, col2 = st.columns(2)
        start_date = col1.date_input("Startdatum", value=date.today())
        end_date = col2.date_input("Enddatum", value=date.today())
        user_id = st.text_input("Nutzer-ID")

        btn_col1, btn_col2, btn_col3 = st.columns(3)

        if btn_col1.button("Verfügbarkeit prüfen"):
            if end_date < start_date:
                st.error("Enddatum darf nicht vor dem Startdatum liegen.")
            else:
                conflict = reservation_service.has_conflict(
                    selected_device_id, start_date, end_date
                )
                if conflict:
                    st.warning("Zeitraum ist bereits belegt.")
                else:
                    st.success("Zeitraum ist frei.")

        if btn_col2.button("Reservierung anlegen"):
            if not user_id.strip():
                st.error("Bitte zuerst eine Nutzer-ID eingeben.")
            elif end_date < start_date:
                st.error("Enddatum darf nicht vor dem Startdatum liegen.")
            else:
                try:
                    res = reservation_service.create_reservation(
                        user_id=user_id.strip(),
                        device_id=selected_device_id,
                        start_date=start_date,
                        end_date=end_date,
                    )
                    st.success(f"Reservierung gespeichert ({res.id}).")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

        if btn_col3.button("Auf FIFO-Warteliste setzen"):
            if not user_id.strip():
                st.error("Bitte zuerst eine Nutzer-ID eingeben.")
            elif end_date < start_date:
                st.error("Enddatum darf nicht vor dem Startdatum liegen.")
            else:
                reservation_service.enqueue_request(
                    user_id=user_id.strip(),
                    device_id=selected_device_id,
                    start_date=start_date,
                    end_date=end_date,
                )
                st.success("Anfrage hinten in die FIFO-Warteliste eingereiht.")
                st.rerun()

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

            delete_id = st.selectbox(
                "Reservierung zum Löschen wählen",
                options=[r.id for r in existing],
            )
            if st.button("Reservierung löschen"):
                if reservation_service.delete_reservation(delete_id):
                    st.success(f"Reservierung {delete_id} gelöscht.")
                    st.rerun()
                else:
                    st.error("Reservierung konnte nicht gelöscht werden.")
        else:
            st.caption("Keine Reservierungen für dieses Gerät.")

        st.subheader("FIFO-Warteliste")
        waitlist = reservation_service.waitlist_for_device(selected_device_id)
        if waitlist:
            st.dataframe(
                [
                    {
                        "Position": idx + 1,
                        "Nutzer": entry.user_id,
                        "Von": entry.start_date.isoformat(),
                        "Bis": entry.end_date.isoformat(),
                    }
                    for idx, entry in enumerate(waitlist)
                ],
                use_container_width=True,
            )
        else:
            st.caption("Keine Einträge auf der Warteliste.")
