import streamlit as st
import pandas as pd
from streamlit_autorefresh import st_autorefresh
from frontend.components.server_cards import render_server_card
from frontend.components.metrics_charts import render_line_chart
from frontend.components.api_client import fetch_cluster_status


def show():
    
    st_autorefresh(interval=2000, key="cluster_monitor_refresh")

    st.markdown('<div class="main-title">Cluster Monitoring</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Real-time health and performance metrics</div>',
                unsafe_allow_html=True)
    st.write("")

    # --- Status du load balancer ---
    status = fetch_cluster_status()
    nodes = status.get("nodes", [])
    healthy = sum(1 for node in nodes if node.get("status") == "healthy")

    # 🔧 latence moyenne calculée UNIQUEMENT sur les nœuds sains
    healthy_nodes = [n for n in nodes if n.get("status") == "healthy"]
    avg_latency = round(
        sum(n.get("latency", 0) for n in healthy_nodes) / max(len(healthy_nodes), 1), 1
    ) if healthy_nodes else 0.0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nodes online", f"{healthy} / {len(nodes)}")
    c2.metric("Avg latency", f"{avg_latency} ms")
    c3.metric("Routing strategy", status.get("strategy", "unknown"))
    c4.metric("Active connections", sum(node.get("conns", 0) for node in nodes))

    st.divider()

    # --- Détails des nœuds ---
    st.markdown("### Node Status")
    for index, node in enumerate(nodes, start=1):
        render_server_card(
            node["name"],
            8000 + index,
            node["status"],
            node.get("cpu", 0),           
            node.get("latency", 0),      
            node.get("requests", 0),      
            index == 1,
        )

    st.divider()

    st.markdown("### Latency evolution")

    if "latency_history" not in st.session_state:
        st.session_state["latency_history"] = []

    if healthy_nodes:
        st.session_state["latency_history"].append(avg_latency)

    history = st.session_state["latency_history"][-20:]

    if len(history) >= 2:
        df = pd.DataFrame({
            "Time": [f"T-{len(history) - i}" for i in range(len(history))],
            "Latency (ms)": history,
        })
        render_line_chart(df, "Time", "Latency (ms)",
                          "Latency — last samples (live)",
                          color="#F59E0B")
    else:
        st.info("En attente de mesures de latence...")

    st.info(
        "ℹ️ Metrics are pulled in real time from the Load Balancer via `/lb/status`. "
        "The latency curve is built from live samples."
    )")
