import streamlit as st

from maintenance_service import MaintenanceService
from reservations import ReservationService


def init_session_state() -> None:
    if "sb_current_device" not in st.session_state:
        st.session_state.sb_current_device = ""

    if "reservation_service" not in st.session_state:
        st.session_state.reservation_service = ReservationService()

    if "maintenance_service" not in st.session_state:
        st.session_state.maintenance_service = MaintenanceService()