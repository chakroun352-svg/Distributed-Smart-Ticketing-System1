import streamlit as st
import random


def _generate_seats(rows=6, cols=10):
    """Generate a seat matrix with mock availability."""
    return {
        f"{chr(65 + r)}{c + 1}": random.choice(["available", "available", "booked"])
        for r in range(rows) for c in range(cols)
    }


def show():
    st.markdown('<div class="main-title">Seat Selection</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Choose your seat and confirm your booking</div>',
                unsafe_allow_html=True)
    st.write("")

    event = st.session_state.get("selected_event")
    if not event:
        st.warning("⚠️ No event selected. Please choose an event from the Events page.")
        return

    st.markdown(f"**Selected event:** {event['name']} — {event['date']} at {event['venue']}")

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### Screen")
        st.markdown(
            '<div style="height:6px;background:linear-gradient(90deg,'
            '#0EA5E9,#8B5CF6);border-radius:4px;margin-bottom:20px;"></div>',
            unsafe_allow_html=True,
        )

        seats = _generate_seats()
        rows = sorted({s[0] for s in seats})

        for row in rows:
            cols_data = [s for s in seats if s[0] == row]
            cols_data.sort(key=lambda s: int(s[1:]))
            cols_ui = st.columns(len(cols_data))
            for i, seat in enumerate(cols_data):
                state = seats[seat]
                key = f"seat_{seat}"
                if state == "booked":
                    cols_ui[i].button("🚫", key=key, disabled=True)
                else:
                    cols_ui[i].button("💺", key=key)

    with col2:
        st.markdown("### Summary")
        st.markdown(f"**Event:** {event['name']}")
        st.markdown(f"**Price:** € {event['price']:.2f}")
        st.markdown("**Available seats:** 128")
        st.divider()
        st.button("✅ Confirm booking", use_container_width=True, type="primary")
        st.button("🗑️ Clear selection", use_container_width=True)

    st.info(
        "ℹ️ Seat availability and confirmation are still simulated. "
        "The next phase will connect them to the reservation API with PostgreSQL locking."
    )