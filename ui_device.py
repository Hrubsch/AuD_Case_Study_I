from datetime import date

import streamlit as st

from devices import Device
from users import User


def render_device_page() -> None:
    st.header("Geräte-Verwaltung") 
    saved_message = st.session_state.pop("device_saved_message", None) #Wenn ein Gerät gespeichert wurde, wird die Nachricht angezeigt und aus dem Session-State entfernt
    if saved_message:
        st.success(saved_message)

    #Laden der Devices und Users aus der Datenbank
    devices = Device.find_all()
    users = User.find_all()
    users_by_id = {user.id: user for user in users}
    tab_edit, tab_overview = st.tabs(["Gerät anlegen / ändern", "Geräteübersicht"])

    # 2 Tabs: Gerät anlegen / ändern und Geräteübersicht 
    with tab_edit:
        device_choices = [-1, *range(len(devices))] #-1 = Neues Gerät, sonst Index des Geräts in der Liste
        selected_index = st.selectbox( #Dropdown Menü
            "Gerät auswählen",
            options=device_choices,
            format_func=lambda index: (
                "Neues Gerät"
                if index == -1
                else (
                    f"{devices[index].inventory_number or 'Ohne ID'} - "
                    f"{devices[index].device_name}"
                )
            ),
        )
        selected_device = (devices[selected_index] if selected_index >= 0 else None)
        form_suffix = str(selected_index)

        if len(users) == 0: #wenn kein User vorhanden ist, wird eine Warnung angezeigt
            st.warning("Lege zuerst einen Nutzer an, bevor du ein Gerät zuweist.")
        else: #dict mit User-IDs und Labels für die Auswahlbox erstellen
            user_ids = [user.id for user in users]
            user_labels = {
                user.id: f"{user.name} ({user.email})"
                for user in users
            }
            default_user_index = 0 #user index für die Auswahlbox, standardmäßig der erste User in der Liste
            if selected_device: # wenn ein Gerät ausgewählt ist, wird der Index des verantwortlichen Users in der Liste gesucht
                default_user_index = next(
                    (
                        index
                        for index, user_id in enumerate(user_ids)
                        if user_id == selected_device.managed_by_user_id
                    ),
                    0,
                )

            with st.form(f"device_form_{form_suffix}"): #Eingabeformular
                inventory_number = st.number_input(
                    "Inventarnummer (ID)",
                    min_value=1,
                    step=1,
                    value=(
                        selected_device.inventory_number
                        if selected_device
                        and selected_device.inventory_number is not None
                        else 101 #Standardwert
                    ),
                    disabled=( #Inventarnummer kann nachträglich nicht geändert werden, wenn ein Gerät ausgewählt ist
                        selected_device is not None
                        and selected_device.inventory_number is not None
                    ),
                    key=f"device_inventory_{form_suffix}",
                )
                device_name = st.text_input(
                    "Gerätename",
                    value=selected_device.device_name if selected_device else "",
                    placeholder="z.B. Beamer",
                    key=f"device_name_{form_suffix}",
                )
                responsible_user_id = st.selectbox(
                    "Verantwortliche Person",
                    options=user_ids,
                    index=default_user_index,
                    format_func=lambda user_id: user_labels[user_id],
                    key=f"device_responsible_{form_suffix}",
                )

                col1, col2 = st.columns(2) # Zwei Spalten für die Eingabe von Wartungsinformationen
                with col1:
                    first_maintenance = st.date_input(
                        "Erste Wartung",
                        value=(
                            selected_device.first_maintenance
                            if selected_device
                            and selected_device.first_maintenance
                            else date.today()
                        ),
                        key=f"device_first_maintenance_{form_suffix}",
                    )
                    maintenance_interval_days = st.number_input(
                        "Wartungsintervall (Tage)",
                        min_value=1,
                        step=1,
                        value=(
                            selected_device.maintenance_interval_days
                            if selected_device
                            else 90
                        ),
                        key=f"device_interval_{form_suffix}",
                    )
                with col2:
                    end_of_life = st.date_input(
                        "End of Life",
                        value=(
                            selected_device.end_of_life
                            if selected_device and selected_device.end_of_life
                            else date(2030, 12, 31)
                        ),
                        key=f"device_end_of_life_{form_suffix}",
                    )
                    maintenance_cost = st.number_input(
                        "Wartungskosten (€)",
                        min_value=0.0,
                        step=10.0,
                        value=(
                            selected_device.maintenance_cost
                            if selected_device
                            else 150.0
                        ),
                        key=f"device_cost_{form_suffix}",
                    )

                submitted = st.form_submit_button("Gerät speichern") #Formular absenden

            if submitted: # Validierung der Eingaben und Speichern des Geräts
                if inventory_number < 1:
                    st.error("Bitte eine Inventarnummer eingeben.")
                elif len(device_name.strip()) == 0:
                    st.error("Bitte einen Gerätenamen eingeben.")
                elif first_maintenance > end_of_life:
                    st.error(
                        "Die erste Wartung darf nicht nach dem End of Life liegen."
                    )
                else:
                    duplicate = Device.find_by_attribute(
                        "inventory_number", int(inventory_number)
                    )
                    if (
                        isinstance(duplicate, Device)
                        and (
                            selected_device is None
                            or duplicate.inventory_number
                            != selected_device.inventory_number
                        )
                    ):
                        st.error("Diese Inventarnummer ist bereits vergeben.")
                    else: #Gerät speichern, entweder ein neues Gerät anlegen oder ein bestehendes aktualisieren
                        device = selected_device or Device(
                            device_name=device_name.strip(),
                            managed_by_user_id=responsible_user_id,
                        ) #Attribute des Geräts zuweisen oder aktualisieren
                        device.inventory_number = int(inventory_number)
                        device.device_name = device_name.strip()
                        device.set_managed_by_user_id(responsible_user_id)
                        device.first_maintenance = first_maintenance
                        device.maintenance_interval_days = int(
                            maintenance_interval_days
                        )
                        device.end_of_life = end_of_life
                        device.maintenance_cost = float(maintenance_cost)

                        device.store_data() #speichern des Devices und Anzeige einer Erfolgsmeldung
                        st.session_state["device_saved_message"] = (
                            f"Gerät „{device.device_name}“ "
                            f"(ID: {device.inventory_number}) gespeichert."
                        )
                        st.rerun()

    with tab_overview: #Zweiter Tab: Geräteübersicht, zeigt alle Geräte in einer Tabelle an
        st.subheader("Aktuelle Geräte")
        if len(devices) == 0:
            st.info("Keine Geräte vorhanden.")
        else:
            device_rows = [] #Tabellenzeilen für die Geräteübersicht erstellen
            for device in devices:
                responsible_user = users_by_id.get(
                    device.managed_by_user_id
                )
                next_maintenance = device.next_maintenance
                device_rows.append(
                    {
                        "ID": device.inventory_number or "—",
                        "Name": device.device_name,
                        "Verantwortlich": (
                            responsible_user.email
                            if responsible_user
                            else device.managed_by_user_id or "—"
                        ),
                        "Nächste Wartung": (
                            next_maintenance.isoformat()
                            if next_maintenance
                            else "—"
                        ),
                        "Wartungsintervall (Tage)": (
                            device.maintenance_interval_days
                        ),
                        "End of Life": (
                            device.end_of_life.isoformat()
                            if device.end_of_life
                            else "—"
                        ),
                        "Wartungskosten (€)": device.maintenance_cost,
                    }
                )
            st.dataframe( #Tabelle anzeigen
                device_rows,
                use_container_width=True,
                hide_index=True,
            )
