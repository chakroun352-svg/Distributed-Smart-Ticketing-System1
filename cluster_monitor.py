import streamlit as st
import pandas as pd
from frontend.components.server_cards import render_server_card
from frontend.components.metrics_charts import render_line_chart


def show():
    st.markdown('<div class="main-title">Cluster Monitoring</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Real-time health and performance metrics</div>',
                unsafe_allow_html=True)
    st.write("")

    # --- Summary ---
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nodes online", "3 / 3")
    c2.metric("Avg latency", "51 ms")
    c3.metric("Throughput", "250 req/s")
    c4.metric("Error rate", "0.2 %")

    st.divider()

    # --- Node details ---
    st.markdown("### Node Status")
    render_server_card("FastAPI Node 1", 8001, "healthy", 24.5, 42, 412, True)
    render_server_card("FastAPI Node 2", 8002, "healthy", 31.2, 51, 398, False)
    render_server_card("FastAPI Node 3", 8003, "healthy", 28.4, 60, 474, False)

    st.divider()

    # --- Latency over time ---
    st.markdown("### Latency evolution")
    df = pd.DataFrame({
        "Time": [f"T-{i}m" for i in range(20, 0, -1)],
        "Latency (ms)": [42, 45, 48, 50, 51, 49, 53, 55, 52, 50,
                         48, 51, 54, 56, 53, 51, 49, 48, 50, 51],
    })
    render_line_chart(df, "Time", "Latency (ms)", "Latency — last 20 minutes",
                      color="#F59E0B")

    st.info("ℹ️ Metrics are simulated for now. Prometheus + Grafana will replace them.")