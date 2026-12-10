import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from frontend.components.metrics_charts import DARK_LAYOUT


def show():
    st.markdown('<div class="main-title">Testing Center</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Load tests, concurrency and resilience benchmarks</div>',
                unsafe_allow_html=True)
    st.write("")

    # --- Config ---
    st.markdown("### 🧪 Test configuration")
    c1, c2, c3 = st.columns(3)
    with c1:
        users = st.slider("Concurrent users", 10, 1000, 100)
    with c2:
        duration = st.slider("Duration (s)", 10, 300, 60)
    with c3:
        strategy = st.selectbox("Strategy", ["Round Robin", "Least Connections",
                                             "Weighted", "Adaptive"])

    st.write("")
    b1, b2 = st.columns([1, 1])
    b1.button("🚀 Launch Locust test", use_container_width=True, type="primary")
    b2.button("🛑 Stop test", use_container_width=True)

    st.divider()

    # --- Comparison chart (mock) ---
    st.markdown("### 📊 Strategy comparison")
    df = pd.DataFrame({
        "Strategy": ["Round Robin", "Least Conn.", "Weighted", "Adaptive"],
        "Avg latency (ms)": [78, 62, 65, 45],
        "Throughput (req/s)": [210, 240, 235, 285],
    })

    fig = go.Figure()
    fig.add_trace(go.Bar(x=df["Strategy"], y=df["Avg latency (ms)"],
                         name="Latency (ms)", marker_color="#EF4444"))
    fig.add_trace(go.Bar(x=df["Strategy"], y=df["Throughput (req/s)"],
                         name="Throughput (req/s)", marker_color="#10B981"))
    fig.update_layout(barmode="group", height=350, title="Algorithm comparison",
                      **DARK_LAYOUT)
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "ℹ️ Benchmarks are currently illustrative. Real results will be measured "
        "with Locust once the cluster is running."
    )