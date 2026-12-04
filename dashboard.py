
import streamlit as st
import plotly.express as px
from database import get_connection
import pandas as pd
from pathlib import Path
import requests
from copilot_ui import render_copilot
from diagnostics_client import fetch_payment_diagnostics
from diagnostics_engine import diagnose_webhook
def load_database_data():

    conn = get_connection()

    try:
        payments = pd.read_sql_query(
            "SELECT * FROM payments",
            conn
        )

        outbox = pd.read_sql_query(
            "SELECT * FROM outbox",
            conn
        )

        return payments, outbox

    finally:
        conn.close()

st.set_page_config(
    page_title="API Diagnostics Copilot",
    layout="wide"
)

st.title("API Diagnostics Copilot")

st.caption(
    "Monitor and troubleshoot API integrations"
)

from app_config import API_LOG_PATH

LOG_PATH = API_LOG_PATH


def load_api_logs():

    if not LOG_PATH.exists():
        return pd.DataFrame()

    return pd.read_json(LOG_PATH, lines=True)


df = load_api_logs()

if df.empty:

    st.warning("No API request logs available")

else:

    total_requests = len(df)

    successful_requests = df[
        df["status"].between(200, 299)
    ]

    success_rate = (
        len(successful_requests)
        / total_requests
        * 100
    )

    avg_latency = df["duration_ms"].mean()

    p95_latency = df["duration_ms"].quantile(0.95)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Requests",
        total_requests
    )

    col2.metric(
        "Success Rate",
        f"{success_rate:.1f}%"
    )

    col3.metric(
        "Average Latency",
        f"{avg_latency:.1f} ms"
    )

    col4.metric(
        "P95 Latency",
        f"{p95_latency:.1f} ms"
    )

    st.subheader("HTTP Status Distribution")

    st.bar_chart(
        df["status"].value_counts().sort_index()
    )

    st.subheader("Recent API Requests")

    st.dataframe(
        df.tail(50).iloc[::-1],
        use_container_width=True,
        hide_index=True
    )


payments, outbox = load_database_data()

st.divider()
st.header("Payment Processing")

if payments.empty:

    st.info("No payments available")

else:

    total = len(payments)

    completed = (
        payments["status"] == "COMPLETED"
    ).sum()

    failed = (
        payments["status"] == "FAILED"
    ).sum()

    pending = (
        payments["status"] == "PENDING"
    ).sum()

    processing = (
        payments["status"] == "PROCESSING"
    ).sum()

    terminal = completed + failed

    completion_rate = (
        f"{completed / terminal * 100:.1f}%"
        if terminal > 0
        else "N/A"
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total Payments", total)
    c2.metric("Completion Rate", completion_rate)
    c3.metric("Pending", pending)
    c4.metric("Processing", processing)
    c5.metric("Failed", failed)
    c5.metric("Completed", completed)

    st.bar_chart(
        payments["status"].value_counts()
    )

    st.dataframe(
        payments[[
            "payment_id",
            "tenant",
            "amount",
            "currency",
            "status",
            "processing_attempts",
            "created_at"
        ]].sort_values(
            "created_at",
            ascending=False
        ).head(50),
        hide_index=True
    )



st.divider()
st.header("Webhook Delivery")

if outbox.empty:

    st.info("No webhook events available")

else:
    delivered_events = outbox[
        outbox["status"] == "DELIVERED"
    ].copy()

    if not delivered_events.empty:

        delivered_events["created_at"] = pd.to_datetime(
            delivered_events["created_at"],
            utc=True
        )

        delivered_events["delivered_at"] = pd.to_datetime(
            delivered_events["delivered_at"],
            utc=True
        )

        delivered_events["delivery_latency"] = (
            delivered_events["delivered_at"]
            - delivered_events["created_at"]
        ).dt.total_seconds()

        avg_latency = delivered_events[
            "delivery_latency"
        ].mean()

        p95_latency = delivered_events[
            "delivery_latency"
        ].quantile(0.95)

        c1, c2 = st.columns(2)

        c1.metric(
            "Average Delivery Latency",
            f"{avg_latency:.2f} seconds"
        )

        c2.metric(
            "P95 Delivery Latency",
            f"{p95_latency:.2f} seconds"
        )
    total_events = len(outbox)

    delivered = (
        outbox["status"] == "DELIVERED"
    ).sum()

    pending = (
        outbox["status"] == "PENDING"
    ).sum()

    delivering = (
        outbox["status"] == "DELIVERING"
    ).sum()

    retry = (
        outbox["status"] == "RETRY"
    ).sum()

    dead_letter = (
        outbox["status"] == "DEAD_LETTER"
    ).sum()

    delivery_rate = (
        delivered / total_events * 100
    )

    c1, c2, c3, c4, c5, c6 = st.columns(6)

    c1.metric("Total Events", total_events)
    c2.metric("Delivery Rate", f"{delivery_rate:.1f}%")
    c3.metric("Pending", pending)
    c4.metric("Delivering", delivering)
    c5.metric("Retry", retry)
    c6.metric("Dead Letter", dead_letter)

    status_counts = (
        outbox["status"]
        .value_counts()
        .reset_index()
    )

    status_counts.columns = ["status", "count"]

    fig = px.pie(
        status_counts,
        names="status",
        values="count",
        title="Webhook Delivery Status",
        hole=0.5,
        color="status",
        color_discrete_map={
            "DELIVERED": "#16a34a",
            "PENDING": "#94a3b8",
            "DELIVERING": "#2563eb",
            "RETRY": "#f59e0b",
            "DEAD_LETTER": "#dc2626"
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+value"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Recent Webhook Events")

    st.dataframe(
        outbox[[
            "event_id",
            "payment_id",
            "tenant",
            "event_type",
            "status",
            "attempts",
            "last_error",
            "created_at",
            "delivered_at"
        ]].sort_values(
            "created_at",
            ascending=False
        ).head(50),
        hide_index=True
    )

st.divider()
st.header("Transaction Diagnostics")

with st.form("payment_search"):

    payment_id = st.text_input(
        "Enter Payment ID"
    )

    submitted = st.form_submit_button(
        "Investigate Payment"
    )

if submitted:

    if not payment_id.strip():

        st.warning("Please enter a payment ID.")

    else:

        try:
            result = fetch_payment_diagnostics(
                payment_id.strip()
            )

            payment = result["payment"]
            events = result["webhooks"]

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Payment Status",
                payment["status"]
            )

            c2.metric(
                "Amount",
                f'{payment["amount"]} {payment["currency"]}'
            )

            c3.metric(
                "Processing Attempts",
                payment["processing_attempts"]
            )

            st.subheader("Payment Lifecycle")

            st.write(
                "Created:",
                payment["created_at"]
            )

            st.write(
                "Processing started:",
                payment["processing_started_at"]
            )

            st.write(
                "Completed:",
                payment["completed_at"]
            )

            st.subheader("Webhook Diagnostics")

            if not events:
                st.info("No webhook events created yet.")

            for event in events:

                with st.container(border=True):

                    c1, c2 = st.columns(2)

                    c1.metric(
                        "Webhook Status",
                        event["status"]
                    )

                    c2.metric(
                        "Delivery Attempts",
                        event["attempts"]
                    )

                    st.write(
                        "Event ID:",
                        event["event_id"]
                    )

                    st.write(
                        "Event Type:",
                        event["event_type"]
                    )

                    if event["last_error"]:
                        st.error(event["last_error"])

                    st.markdown("**Recommended Action**")

                    st.info(diagnose_webhook(event))

        except requests.HTTPError as error:

            status = error.response.status_code

            if status == 404:
                st.warning("Payment not found.")

            elif status in (401, 403):
                st.error("Access denied.")

            else:
                st.error(f"API returned HTTP {status}")

        except requests.RequestException:

            st.error("Unable to connect to payment API.")


st.divider()

render_copilot()