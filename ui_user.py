import streamlit as st

from users import User


def render_user_page():

    st.title("Nutzerverwaltung")

    users = User.find_all() # Alle Nutzer aus der Datenbank abrufen

    # Nutzerübersicht
    st.subheader("Registrierte Nutzer")

    if users: #Wenn Nutzer vorhanden sind, diese in einer Tabelle anzeigen
        user_data = [
            {
                "ID": user.id,
                "Name": user.name,
                "E-Mail": user.email,
            }
            for user in users
        ]

        st.dataframe(
            user_data,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Noch keine Nutzer vorhanden.")

    st.divider()

    # Neuen Nutzer anlegen
    st.subheader("Neuen Nutzer hinzufügen")

    with st.form("add_user"):
        user_id = st.text_input("Nutzer-ID")
        user_name = st.text_input("Name")
        user_email = st.text_input("E-Mail-Adresse")

        submitted = st.form_submit_button("Nutzer hinzufügen")

        if submitted:
            if len(user_id.strip()) == 0 or len(user_name.strip()) == 0 or len(user_email.strip()) == 0: # Validierung der Eingaben
                st.error("Bitte alle Felder ausfüllen.")

            elif User.find_by_attribute("id", user_id): # Überprüfen, ob die Nutzer-ID bereits existiert
                st.error("Diese Nutzer-ID existiert bereits.")

            else:
                user = User(user_id, user_name, user_email) #sonst einen neuen Nutzer erstellen und in der Datenbank speichern
                user.store_data()

                st.success("Nutzer erfolgreich angelegt.") #Erfolgsmeldung anzeigen
                st.rerun()

    st.divider()

    # Nutzer löschen
    st.subheader("Nutzer löschen")

    if users:
        selected_user = st.selectbox( #Eingabefeld zum Auswählen eines Nutzers, der gelöscht werden soll
            "Nutzer auswählen",
            options=users,
            format_func=lambda user:
                f"{user.name} ({user.id})",
            key="delete_user"
        )

        if st.button("Nutzer löschen", type="secondary"): # Wenn der Button gedrückt wird, den ausgewählten Nutzer löschen
            selected_user.delete()
            st.success("Nutzer gelöscht.")
            st.rerun()
