import os

import requests
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Civic complaints")
st.title("Report a problem in your area")

with st.form("new", clear_on_submit=True):
    category = st.selectbox("Type of problem", ["Road", "Water", "Electricity", "Garbage", "Other"])
    area = st.text_input("Area or street", max_chars=100)
    description = st.text_area("What is wrong?", max_chars=1000)
    send = st.form_submit_button("Send complaint")

try:
    if send:
        r = requests.post(f"{API}/complaints", timeout=10,
                          json={"category": category, "area": area.strip(), "description": description.strip()})
        if r.status_code == 201:
            st.success(f"Complaint #{r.json()['id']} sent")
        else:
            st.error("Enter an area (2+ characters) and a description (5+ characters).")

    st.subheader("Reported problems")
    r = requests.get(f"{API}/complaints", timeout=10)
    r.raise_for_status()
    if not r.json():
        st.info("No complaints yet. Send the first one above.")
    for c in r.json():
        with st.container(border=True):
            st.text(f"#{c['id']}  {c['category']} in {c['area']}  ({c['status']})")
            st.text(c["description"])
except requests.RequestException:
    st.error("Cannot reach the backend. Check that it is running, then reload.")
