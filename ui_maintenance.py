from datetime import date

import streamlit as st

from maintenance_service import MaintenanceService
from devices import Device



def render_maintenance_page() -> None:
    maintenance_service: MaintenanceService = st.session_state["maintenance_service"]
    st.title("Wartung & Quartalskosten")

    st.subheader("Quartalskosten")

    col1, col2 = st.columns(2)

    year = col1.number_input("Jahr", min_value=2020, max_value=2100, value=2027, step=1)
    quarter = col2.selectbox("Quartal", options=[1, 2, 3, 4], index=0)
    total_cost = maintenance_service.cost_per_quarter(int(year), int(quarter))
    st.metric(f"Quartalskosten Q{quarter}/{year}", f"{total_cost:.2f} €")

    st.divider()

    st.subheader("Nächste Wartungstermine")
    devices = Device.find_all()

    if not devices:
        st.info("Keine Geräte vorhanden.")

    else:
        maintenance_data = []
        for device in devices:
            next_date = maintenance_service.next_maintenance(device.inventory_number)
            maintenance_data.append({
                "Inventarnummer": device.inventory_number,
                "Gerät": device.device_name,
                "Nächste Wartung": (
                    next_date.strftime("%d.%m.%Y")
                    if next_date else "Nicht geplant"
                ),
                "Intervall (Tage)": device.maintenance_interval_days,
                "Wartungskosten": f"{device.maintenance_cost:.2f} €"
            })

        st.dataframe(
            maintenance_data,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.subheader("Wartungstermin verschieben")
    if devices:

        device_map = {
            f"{d.inventory_number} – {d.device_name}":
                d.inventory_number
            for d in devices
        }

        selected_label = st.selectbox(
            "Gerät auswählen",
            options=list(device_map.keys()),
            key="maintenance_device"
        )

        selected_device_id = device_map[selected_label]

        current_date = maintenance_service.next_maintenance(
            selected_device_id
        )
        if current_date:
            st.write(f"Aktueller Wartungstermin: "f"**{current_date.strftime('%d.%m.%Y')}**")
        else:
            st.warning("Für dieses Gerät ist aktuell kein Wartungstermin geplant.")

        new_date = st.date_input(
            "Neuen Wartungstermin auswählen",
            value=current_date or date.today(),
            min_value=date.today(),
            key="new_maintenance_date"
        )

        if st.button("Wartungstermin verschieben"):
            try:
                maintenance_service.reschedule_maintenance(selected_device_id, new_date)

                st.success(f"Wartungstermin erfolgreich auf " f"{new_date.strftime('%d.%m.%Y')} verschoben.")

                st.rerun()

            except ValueError as exc:
                st.error(str(exc))
