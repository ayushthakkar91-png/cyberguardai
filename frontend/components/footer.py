"""
Reusable footer component displayed on every page.
Shows Student name, ID, and Supervisor name.
"""

import streamlit as st
from utils.config import STUDENT_NAME, STUDENT_ID, SUPERVISOR


def render_footer():
    """Render a consistent footer across all pages."""
    st.markdown("---")
    st.markdown(f"""
<div class="app-footer">
    <strong>{STUDENT_NAME}</strong> &nbsp;|&nbsp;
    <strong>Student ID:</strong> {STUDENT_ID} &nbsp;|&nbsp;
    <strong>Supervisor:</strong> {SUPERVISOR}
</div>
""", unsafe_allow_html=True)
