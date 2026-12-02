
import streamlit as st
import pandas as pd
from frontend.components.metrics_charts import(
render_line_chart, render_bar_chart, render_pie_chart,
)


def show ():
    st.markdown('<<div class="main-title">System Dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">Distributed Smart Ticketing — Management Overview</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    # --- KPI cards ---
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Events", "24", "+3")
    c2.metric("Total Bookings", "1,284", "+12%")
    c3.metric("Available Seats", "3,560")
    c4.metric("Active Nodes", "3 / 3")

    st.divider()

    # --- Chart 1: throughput over time ---
    left, right = st.columns([1.6, 1])
    with left:
        df = pd.DataFrame({
            "Time": [f"T-{i}m" for i in range(20, 0, -1)],
            "Throughput (req/s)": [120, 132, 145, 150, 160, 155, 170,
                                   182, 190, 205, 210, 215, 220, 218,
                                   225, 230, 228, 240, 245, 250],
        })
        render_line_chart(df, "Time", "Throughput (req/s)",
                          "Throughput — last 20 minutes", color="#10B981")

    with right:
        render_pie_chart(
            ["Node 1", "Node 2", "Node 3"],
            [420, 380, 484],
            "Requests distribution",
        )

    # --- Chart 2: bookings per event ---
    df2 = pd.DataFrame({
        "Event": ["Concert A", "Concert B", "Theatre C", "Match D", "Festival E"],
        "Bookings": [320, 275, 210, 180, 299],
    })
    render_bar_chart(df2, "Event", "Bookings", "Bookings per Event",
                     color="#8B5CF6")

    # --- Info banner ---
    st.info(
        "ℹ️ This dashboard currently uses **demonstration data**. "
        "It will be connected to the FastAPI cluster in the next phase."
    )
