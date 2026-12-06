import streamlit as st
from frontend.components.server_cards import render_server_card

def show():
    # Titre propre sans emoji
    st.markdown('<div class="main-title">System Control</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Cluster orchestration and load balancer configuration</div>', unsafe_allow_html=True)
    
    # Espacement
    st.write("")

    # Section Load Balancer
    st.markdown("<h3 style='font-size:16px;color:#F8FAFC;'>Routing Configuration</h3>", unsafe_allow_html=True)
    
    # Utilisation de colonnes avec un style pro
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.selectbox("Algorithm", ["Round Robin", "Least Connections", "Weighted Round Robin", "Adaptive AI"])
    with col2:
        st.slider("Health Check Interval (seconds)", 1, 60, 5)
    with col3:
        st.selectbox("Failover Strategy", ["Automatic", "Manual Override"])
        
    st.write("")
    
    # Boutons d'action avec icônes SVG (via HTML dans un bouton)
    b1, b2, b3 = st.columns(3)
    with b1:
        st.button("Start Cluster", use_container_width=True, type="primary")
    with b2:
        st.button("Pause Traffic", use_container_width=True)
    with b3:
        st.button("Reset Routing", use_container_width=True)

    st.divider()

    # Section Nœuds
    st.markdown("<h3 style='font-size:16px;color:#F8FAFC;'>Cluster Infrastructure</h3>", unsafe_allow_html=True)
    nodes = [
        ("Node 01", 8001, "healthy", 24.5, 42, 412, True),
        ("Node 02", 8002, "healthy", 31.2, 51, 398, False),
        ("Node 03", 8003, "degraded", 78.9, 210, 474, False),
    ]
    for name, port, status, cpu, lat, req, primary in nodes:
        render_server_card(name, port, status, cpu, lat, req, primary)

    st.divider()

    # Simulation de pannes
    st.markdown("<h3 style='font-size:16px;color:#F8FAFC;'>Fault Injection</h3>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("Trigger Node 01 Failure", use_container_width=True):
            st.error("Node 01 marked as OFFLINE. Failover initiated.")
    with c2:
        if st.button("Trigger Node 02 Failure", use_container_width=True):
            st.error("Node 02 marked as OFFLINE. Failover initiated.")
    with c3:
        if st.button("Trigger Node 03 Failure", use_container_width=True):
            st.error("Node 03 marked as OFFLINE. Failover initiated.")