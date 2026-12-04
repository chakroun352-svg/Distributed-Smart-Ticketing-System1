import streamlit as st


MOCK_BOOKINGS = [
    {"id": "BK-1042", "event": "Symphony Night", "date": "2025-06-12",
     "seat": "B4", "status": "Confirmed", "price": 45.0},
    {"id": "BK-1043", "event": "Tech Conference 2025", "date": "2025-07-03",
     "seat": "H12", "status": "Confirmed", "price": 80.0},
    {"id": "BK-1044", "event": "Theatre — Le Misanthrope", "date": "2025-06-28",
     "seat": "F7", "status": "Pending", "price": 30.0},
]


def show():
    st.markdown('<div class="main-title">My Bookings</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Your ticket history</div>',
                unsafe_allow_html=True)
    st.write("")

    if not MOCK_BOOKINGS:
        st.info("You have no bookings yet.")
        return

    status_colors = {"Confirmed": "#10B981", "Pending": "#F59E0B",
                     "Cancelled": "#EF4444"}

    for b in MOCK_BOOKINGS:
        color = status_colors.get(b["status"], "#6B7280")
        st.markdown(f"""
        <div style="background:#111827;border:1px solid #263449;
                    border-radius:12px;padding:18px;margin-bottom:12px;">
            <div style="display:flex;justify-content:space-between;">
                <div>
                    <div style="font-size:16px;font-weight:700;color:#F8FAFC;">
                        {b['event']}
                    </div>
                    <div style="color:#94A3B8;font-size:13px;margin-top:4px;">
                        Booking {b['id']} · Seat {b['seat']} · {b['date']}
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="color:{color};font-weight:600;font-size:13px;">
                        ● {b['status']}
                    </div>
                    <div style="color:#60A5FA;font-size:16px;font-weight:700;margin-top:6px;">
                        € {b['price']:.2f}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)