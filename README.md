# 📡 API Uptime & Latency Monitor

A real-time service observability and health-check tool built with **Python**, **Streamlit**, **Requests**, **SQLite**, and **Plotly**. It sends live HTTP requests to external APIs, measures response latency in milliseconds, and persists historical uptime metrics.

![Python](https://shields.io)
![Streamlit](https://shields.io)
![SQLite](https://shields.io)
![Plotly](https://shields.io)

## ✨ Key Features

* **Live HTTP Health Checks:** Sends real `GET` requests with timeout handling to verify HTTP status codes (`200 OK`, errors, or timeouts).
* **Latency Benchmarking:** Measures exact round-trip response time in milliseconds (`ms`) for each endpoint.
* **Custom Endpoint Testing:** Allows users to ping any custom URL via the sidebar form.
* **Persistent SQLite Storage:** Automatically logs every check in a local SQLite database (`uptime_logs.db`) to track historical performance.

## 📁 Project Structure

```text
api-uptime-monitor/
├── app.py              # Main Streamlit dashboard, HTTP ping logic & SQLite persistence
├── requirements.txt    # Project dependencies
└── README.md           # Project documentation
```

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd api-uptime-monitor
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```
