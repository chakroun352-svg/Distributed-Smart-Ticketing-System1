import streamlit as st
import pandas as pd


MOCK_EVENTS = [
    {"id": 1, "name": "Symphony Night", "category": "Concert",
     "date": "2025-06-12", "venue": "Parma Auditorium",
     "seats_total": 300, "seats_available": 128, "price": 45.0},
    {"id": 2, "name": "Tech Conference 2025", "category": "Conference",
     "date": "2025-07-03", "venue": "Fiera di Parma",
     "seats_total": 500, "seats_available": 240, "price": 80.0},
    {"id": 3, "name": "Theatre — Le Misanthrope", "category": "Theatre",
     "date": "2025-06-28", "venue": "Teatro Regio",
     "seats_total": 200, "seats_available": 45, "price": 30.0},
    {"id": 4, "name": "Basket Final", "category": "Sport",
     "date": "2025-08-15", "venue": "PalaBanca",
     "seats_total": 450, "seats_available": 320, "price": 25.0},
]


def show():
    st.markdown('<div class="main-title">Events Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Browse and manage available events</div>', unsafe_allow_html=True)
    st.write("")

    # --- Filters ---
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        search = st.text_input("Search event", placeholder="Event name...")
    with col2:
        category = st.selectbox(
            "Category",
            ["All", "Concert", "Conference", "Theatre", "Sport"],
        )
    with col3:
        st.write("")
        st.write("")
        if st.button("+ New Event", use_container_width=True, type="primary"):
            st.info("Creation module will be available soon.")

    # --- Filtering ---
    events = MOCK_EVENTS
    if search:
        events = [e for e in events if search.lower() in e["name"].lower()]
    if category != "All":
        events = [e for e in events if e["category"] == category]

    st.write("")
    st.markdown(f"**{len(events)} event(s) found**")
    st.divider()

    # --- Event cards ---
    for ev in events:
        availability = ev["seats_available"] / ev["seats_total"]
        bar_color = "#10B981" if availability > 0.5 else ("#F59E0B" if availability > 0.2 else "#EF4444")

        # Le code HTML est mis en une seule ligne pour éviter les erreurs d'indentation Python
        html_card = f"""<div style="background:#0F172A; border:1px solid #1E293B; border-radius:8px; padding:20px; margin-bottom:12px;"><div style="display:flex; justify-content:space-between; align-items:start;"><div><div style="font-size:18px; font-weight:600; color:#F8FAFC;">{ev['name']}</div><div style="color:#94A3B8; font-size:13px; margin-top:4px;">{ev['category']} &middot; {ev['date']} &middot; {ev['venue']}</div></div><div style="text-align:right;"><div style="font-size:20px; font-weight:700; color:#60A5FA;">€ {ev['price']:.2f}</div></div></div><div style="margin-top:20px;"><div style="display:flex; justify-content:space-between; color:#94A3B8; font-size:12px; margin-bottom:6px;"><span>Available Seats</span><span>{ev['seats_available']} / {ev['seats_total']}</span></div><div style="background:#1E293B; border-radius:4px; height:6px; overflow:hidden;"><div style="width:{availability*100:.0f}%; background:{bar_color}; height:100%; border-radius:4px;"></div></div></div></div>"""
        
        st.markdown(html_card, unsafe_allow_html=True)

        b1, b2, _ = st.columns([1, 1, 4])
        with b1:
            if st.button("Book now", key=f"book_{ev['id']}", use_container_width=True):
                st.session_state["selected_event"] = ev
                st.success(f"Event selected: {ev['name']}. Go to Seat Booking.")
        with b2:
            if st.button("Edit", key=f"edit_{ev['id']}", use_container_width=True):
                st.info("Edition module will be available in the admin phase.")
