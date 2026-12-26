import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import pandas as pd


DARK_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#E2E8F0", size=12),
    margin=dict(l=10, r=10, t=30, b=10),
    xaxis=dict(gridcolor="#1E293B", linecolor="#334155"),
    yaxis=dict(gridcolor="#1E293B", linecolor="#334155"),
)


def render_line_chart(df: pd.DataFrame, x: str, y: str, title: str,
                      color: str = "#3B82F6"):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df[x], y=df[y], mode="lines",
        line=dict(color=color, width=2.5),
        fill="tozeroy",
        fillcolor="rgba(59,130,246,0.12)",
        name=y,
    ))
    fig.update_layout(title=title, height=280, **DARK_LAYOUT)
    st.plotly_chart(fig, use_container_width=True)


def render_bar_chart(df: pd.DataFrame, x: str, y: str, title: str,
                     color: str = "#8B5CF6"):
    fig = px.bar(df, x=x, y=y, title=title)
    fig.update_traces(marker_color=color)
    fig.update_layout(height=280, **DARK_LAYOUT)
    st.plotly_chart(fig, use_container_width=True)


def render_pie_chart(labels, values, title: str):
    fig = go.Figure(data=[go.Pie(
        labels=labels, values=values, hole=0.55,
        marker=dict(colors=["#3B82F6", "#8B5CF6", "#10B981", "#F59E0B"]),
    )])
    fig.update_layout(title=title, height=280, **DARK_LAYOUT)
    st.plotly_chart(fig, use_container_width=True)