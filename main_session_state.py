import streamlit as st

from maintenance_service import MaintenanceService
from reservations import ReservationService

if "sb_current_device" not in st.session_state:
    st.session_state.sb_current_device = ""

if "reservation_service" not in st.session_state:
    st.session_state.reservation_service = ReservationService()

if "maintenance_service" not in st.session_state:
    st.session_state.maintenance_service = MaintenanceService()

# Eine Überschrift der ersten Ebene
st.write("# Gerätemanagement")

# Eine Überschrift der zweiten Ebene
st.write("## Geräteauswahl")

# Eine Auswahlbox mit hard-coded Optionen, das Ergebnis
st.session_state.sb_current_device = st.selectbox(
    label="Gerät auswählen",
    options=["Gerät_A", "Gerät_B"],
)

st.write(f"Das ausgewählte Gerät ist {st.session_state.sb_current_device}")