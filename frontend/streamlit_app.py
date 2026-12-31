import os

import requests
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")

ICONS = {"Road": "🛣️", "Water": "💧", "Electricity": "💡", "Garbage": "🗑️", "Other": "📌"}

st.set_page_config(page_title="Civic complaints", page_icon="🏙️")

st.markdown(
    """
    <style>
    .block-container { max-width: 780px; padding-top: 3.5rem; }
    .hero {
        background: #12372a; color: #ffffff; padding: 28px 32px;
        border-radius: 14px; border-bottom: 6px solid #f2b705; margin-bottom: 8px;
    }
    .hero h1 { color: #ffffff; font-size: 1.9rem; margin: 0; padding: 0; }
    .hero p { color: #d8e6df; margin: 8px 0 0; }
    [data-testid="stMetric"] {
        background: rgba(18, 55, 42, 0.07); border-radius: 10px; padding: 12px 16px;
    }
    </style>
    <div class="hero">
        <h1>Civic complaints</h1>
        <p>Report a problem in your area and see what others have reported.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

summary = st.container()
new_tab, list_tab = st.tabs(["New complaint", "Reported problems"])

with new_tab:
    with st.form("new", clear_on_submit=True):
        category = st.selectbox(
            "Type of problem", list(ICONS), format_func=lambda c: f"{ICONS[c]}  {c}"
        )
        area = st.text_input(
            "Area or street", max_chars=100, placeholder="For example: G-10 Markaz"
        )
        description = st.text_area(
            "What is wrong?",
            max_chars=1000,
            placeholder="Describe the problem and how long it has been there",
        )
        send = st.form_submit_button(
            "Send complaint", type="primary", use_container_width=True
        )

    if send:
        try:
            r = requests.post(
                f"{API}/complaints",
                timeout=10,
                json={
                    "category": category,
                    "area": area.strip(),
                    "description": description.strip(),
                },
            )
            if r.status_code == 201:
                st.success(f"Complaint #{r.json()['id']} sent")
            else:
                st.error(
                    "Not sent. Enter an area (2+ characters) and a description (5+ characters)."
                )
        except requests.RequestException:
            st.error("Not sent. The server cannot be reached, so try again shortly.")

try:
    r = requests.get(f"{API}/complaints", timeout=10)
    r.raise_for_status()
    complaints = r.json()
except requests.RequestException:
    list_tab.error("Cannot load complaints. Reload the page in a moment.")
    st.stop()

with summary:
    total_col, open_col, area_col = st.columns(3)
    total_col.metric("Total complaints", len(complaints))
    open_col.metric("Open", sum(c["status"].lower() == "open" for c in complaints))
    area_col.metric("Areas", len({c["area"].strip().lower() for c in complaints}))

with list_tab:
    filter_col, search_col = st.columns(2)
    chosen = filter_col.selectbox("Show type", ["All"] + list(ICONS))
    search = search_col.text_input("Search by area", placeholder="For example: F-8")

    shown = [
        c
        for c in complaints
        if chosen in ("All", c["category"]) and search.strip().lower() in c["area"].lower()
    ]

    if not complaints:
        st.info("No complaints yet. Send the first one from the New complaint tab.")
    elif not shown:
        st.info("Nothing matches. Change the type or clear the search.")

    for c in shown:
        with st.container(border=True):
            title_col, status_col = st.columns([4, 1])
            icon = ICONS.get(c["category"], "📌")
            title_col.markdown(f"**{icon}  {c['category']}**  · #{c['id']}")
            color = "orange" if c["status"].lower() == "open" else "green"
            status_col.markdown(f":{color}[● {c['status']}]")
            # st.text keeps user input as plain text
            st.text(c["area"])
            st.text(c["description"])
