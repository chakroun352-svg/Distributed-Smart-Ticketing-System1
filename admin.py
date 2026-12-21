import time
import streamlit as st
from frontend.components.server_cards import render_server_card
from frontend.components.api_client import (
    set_strategy, simulate_failure, fetch_cluster_status,
)


def show():
    st.markdown('<div class="main-title">System Control</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Cluster orchestration and load balancer configuration</div>', unsafe_allow_html=True)

    st.markdown("<h3 style='font-size:16px;color:#F8FAFC;'>Routing Configuration</h3>", unsafe_allow_html=True)
    algorithm = st.selectbox("Algorithm", ["Round Robin", "Least Connections", "Adaptive AI"])

    if st.button("Apply Algorithm", use_container_width=True, type="primary"):
        mapping = {
            "Round Robin": "round_robin",
            "Least Connections": "least_connections",
            "Adaptive AI": "adaptive",
        }
        ok, result = set_strategy(mapping[algorithm])
        if ok:
            st.success(f"Routing changed to {algorithm}")
            time.sleep(0.3)
            st.rerun()
        else:
            st.error(result.get("detail", "Load balancer unavailable"))

    st.divider()
    st.markdown("<h3 style='font-size:16px;color:#F8FAFC;'>Cluster Infrastructure</h3>", unsafe_allow_html=True)

    status = fetch_cluster_status()
    nodes = status.get("nodes", [])
    if not nodes:
        st.error("Load balancer unavailable on port 8081.")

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
    st.markdown("<h3 style='font-size:16px;color:#F8FAFC;'>Fault Injection</h3>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)

    for column, node_name, label in (
        (c1, "node1", "Trigger Node 01 Failure"),
        (c2, "node2", "Trigger Node 02 Failure"),
        (c3, "node3", "Trigger Node 03 Failure"),
    ):
        with column:
            if st.button(label, use_container_width=True, key=f"fail_{node_name}"):
                ok, result = simulate_failure(node_name)
                if ok:
                    st.error(f"{node_name} marked OFFLINE")
                    time.sleep(0.5)
                    st.rerun()      
                else:
                    st.error(result.get("detail", "Action failed"))

            if st.button(f"Recover {node_name}", use_container_width=True, key=f"recover_{node_name}"):
                ok, result = simulate_failure(node_name, recover=True)
                if ok:
                    st.success(f"{node_name} recovered")
                    time.sleep(0.5)
                    st.rerun()      
                else:
                    st.error(result.get("detail", "Action failed"))
