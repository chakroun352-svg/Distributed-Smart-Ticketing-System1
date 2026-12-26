import streamlit as st

def render_server_card(node_name: str, port: int, status: str, cpu: float,
                       latency: float, requests: int, is_primary: bool = False):
    
    status_color = {
        "healthy": "#10B981",
        "degraded": "#F59E0B",
        "unhealthy": "#EF4444",
        "offline": "#6B7280",
    }.get(status.lower(), "#6B7280")

    primary_badge = (
        '<span style="background:#2563EB;color:#fff;font-size:10px;font-weight:600;padding:2px 6px;border-radius:4px;margin-left:8px;letter-spacing:0.5px;">PRIMARY</span>'
        if is_primary else ""
    )
    
    cpu_color = "#10B981" if cpu < 50 else ("#F59E0B" if cpu < 80 else "#EF4444")

    
    html = f"""<div style="background:#0F172A;border:1px solid #1E293B;border-radius:8px;padding:16px 20px;margin-bottom:12px;display:flex;align-items:center;justify-content:space-between;"><div style="width:25%;"><div style="font-size:15px;font-weight:600;color:#F8FAFC;">{node_name}{primary_badge}</div><div style="color:#64748B;font-size:12px;margin-top:2px;">Port {port}</div></div><div style="width:15%;"><div style="display:flex;align-items:center;gap:6px;"><div style="width:8px;height:8px;border-radius:50%;background:{status_color};box-shadow:0 0 8px {status_color};"></div><span style="color:{status_color};font-weight:500;font-size:13px;text-transform:capitalize;">{status}</span></div></div><div style="width:60%;display:flex;gap:24px;justify-content:flex-end;"><div style="text-align:right;"><div style="color:#64748B;font-size:11px;text-transform:uppercase;">CPU Load</div><div style="color:#F1F5F9;font-size:14px;font-weight:600;">{cpu:.1f}%</div><div style="width:60px;height:4px;background:#1E293B;border-radius:2px;margin-top:4px;"><div style="width:{cpu}%;height:100%;background:{cpu_color};border-radius:2px;"></div></div></div><div style="text-align:right;"><div style="color:#64748B;font-size:11px;text-transform:uppercase;">Latency</div><div style="color:#F1F5F9;font-size:14px;font-weight:600;">{latency:.0f} ms</div></div><div style="text-align:right;"><div style="color:#64748B;font-size:11px;text-transform:uppercase;">Requests</div><div style="color:#F1F5F9;font-size:14px;font-weight:600;">{requests}</div></div></div></div>"""
    
    st.markdown(html, unsafe_allow_html=True)