import sqlite3
import time
from datetime import datetime

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(
    page_title="API Uptime & Latency Monitor", page_icon="📡", layout="wide"
)

# Initialize SQLite database
conn = sqlite3.connect("uptime_logs.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        service_name TEXT,
        url TEXT,
        status_code INTEGER,
        response_time_ms REAL,
        is_online INTEGER,
        checked_at TEXT
    )
    """
)
conn.commit()

# Default endpoints to monitor
DEFAULT_SERVICES = [
    {"name": "GitHub API", "url": "https://github.com"},
    {"name": "ViaCEP API", "url": "https://viacep.com.br"},
    {"name": "JSONPlaceholder", "url": "https://typicode.com"},
    {"name": "PokeAPI", "url": "https://pokeapi.co"},
]


def check_endpoint(name, url):
    start_time = time.time()
    try:
        response = requests.get(url, timeout=5)
        latency = round((time.time() - start_time) * 1000, 2)
        status_code = response.status_code
        is_online = 1 if 200 <= status_code < 400 else 0
    except requests.RequestException:
        latency = round((time.time() - start_time) * 1000, 2)
        status_code = 0
        is_online = 0

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        """
        INSERT INTO logs (service_name, url, status_code, response_time_ms, is_online, checked_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (name, url, status_code, latency, is_online, timestamp),
    )
    conn.commit()


# Sidebar: Add custom URL to test
st.sidebar.header("➕ Test Custom Endpoint")
with st.sidebar.form("custom_url_form", clear_on_submit=True):
    custom_name = st.text_input("Service Name", placeholder="e.g., My Portfolio")
    custom_url = st.text_input("URL", placeholder="https://example.com")
    test_custom = st.form_submit_button("Ping Endpoint")

    if test_custom and custom_name and custom_url:
        if not custom_url.startswith(("http://", "https://")):
            custom_url = "https://" + custom_url
        check_endpoint(custom_name, custom_url)
        st.sidebar.success(f"Checked {custom_name}!")

# Header & Action Button
st.title("📡 API Uptime & Latency Monitor")
st.markdown(
    "Real-time health check dashboard that pings external APIs, measures response latency (ms), and logs historical uptime in **SQLite**."
)

if st.button("🔄 Run Health Check on All Default APIs", type="primary"):
    with st.spinner("Pinging endpoints..."):
        for svc in DEFAULT_SERVICES:
            check_endpoint(svc["name"], svc["url"])
    st.success("Health check completed!")

# Load logs from database
df = pd.read_sql_query("SELECT * FROM logs ORDER BY id DESC", conn)

if df.empty:
    st.info(
        "No health checks recorded yet. Click **Run Health Check on All Default APIs** above or test a custom URL in the sidebar."
    )
else:
    # KPIs
    total_checks = len(df)
    uptime_pct = (df["is_online"].sum() / total_checks) * 100
    avg_latency = df[df["is_online"] == 1]["response_time_ms"].mean()
    avg_latency = avg_latency if pd.notna(avg_latency) else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Health Checks", f"{total_checks}")
    col2.metric("Overall Uptime", f"{uptime_pct:.1f}%")
    col3.metric("Average Response Time", f"{avg_latency:.1f} ms")

    st.divider()

    # Charts
    c1, c2 = st.columns(2)

    with c1:
        avg_by_service = (
            df.groupby("service_name")["response_time_ms"].mean().reset_index()
        )
        fig_lat = px.bar(
            avg_by_service,
            x="service_name",
            y="response_time_ms",
            color="service_name",
            title="Average Latency (ms) by Service",
            text_auto=".1f",
        )
        st.plotly_chart(fig_lat, use_container_width=True)

    with c2:
        fig_history = px.line(
            df.iloc[::-1],
            x="checked_at",
            y="response_time_ms",
            color="service_name",
            markers=True,
            title="Response Time History (ms)",
        )
        st.plotly_chart(fig_history, use_container_width=True)

    # Logs Table
    st.subheader("📋 Recent Ping Logs")
    display_df = df[
        ["checked_at", "service_name", "url", "status_code", "response_time_ms"]
    ]
    st.dataframe(display_df, use_container_width=True, hide_index=True)
