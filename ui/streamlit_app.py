
"""
Streamlit UI - Banking Dashboard + Reports + AI Assistant.
The UI communicates with the FastAPI backend.
Run: streamlit run ui/streamlit_app.py
"""

import os
import uuid
from datetime import date

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Bank AI Assistant",
    page_icon="🏦",
    layout="wide"
)


def api_get(path: str, **params):
    params = {k: v for k, v in params.items() if v}
    response = requests.get(
        f"{API_URL}{path}",
        params=params,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def rupees(x):
    return f"₹{x:,.0f}"


# ---------------- Sidebar ----------------

st.sidebar.title("🏦 Sample Bank")

start = st.sidebar.date_input(
    "Start date",
    date(2026, 1, 1)
)

end = st.sidebar.date_input(
    "End date",
    date(2026, 10, 31)
)

s, e = str(start), str(end)

if start > end:
    st.error("Start date cannot be after end date.")
    st.stop()


tab_dash, tab_report, tab_chat = st.tabs(
    ["📊 Dashboard", "📄 Reports", "🤖 AI Assistant"]
)


# ================= TAB 1: DASHBOARD =================

with tab_dash:

    try:
        cash = api_get("/analytics/cash-flow", start=s, end=e)
        loans = api_get("/analytics/loans", start=s, end=e)
        acc = api_get("/analytics/accounts")

        revenue = pd.DataFrame(
            api_get("/analytics/branch-revenue", start=s, end=e)
        )

        # KPI cards
        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Incoming", rupees(cash["incoming"]))
        c2.metric("Outgoing", rupees(cash["outgoing"]))

        total_volume = (
            revenue["total_business_volume"].sum()
            if not revenue.empty and "total_business_volume" in revenue.columns
            else 0
        )

        c3.metric("Total Business Volume", rupees(total_volume))
        c4.metric(
            "Loan Approval Rate",
            f"{loans['approval_rate_pct']}%"
        )

        # Branch Business Volume
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Branch Business Volume")

            if not revenue.empty:
                fig = px.bar(
                    revenue,
                    x="branch_name",
                    y=["transaction_volume", "loan_principal"],
                    barmode="group",
                    labels={
                        "value": "Amount (₹)",
                        "branch_name": "Branch",
                        "variable": "Business Type"
                    }
                )
                st.plotly_chart(fig, width="stretch")
            else:
                st.info("No branch data available for this date range.")

        # Monthly Cash Flow
        with col2:
            st.subheader("Monthly Incoming vs Outgoing")

            flow = pd.DataFrame(
                api_get("/analytics/cash-flow/monthly", start=s, end=e)
            )

            if not flow.empty:
                fig = px.line(
                    flow,
                    x="month",
                    y=["incoming", "outgoing"],
                    markers=True,
                    labels={"value": "Amount (₹)"}
                )
                st.plotly_chart(fig, width="stretch")
            else:
                st.info("No monthly cash flow data available.")

        # Loan charts
        col3, col4 = st.columns(2)

        with col3:
            st.subheader("Loan Status")

            status = pd.DataFrame(
                loans["by_status"].items(),
                columns=["status", "count"]
            )

            if not status.empty:
                fig = px.pie(
                    status,
                    names="status",
                    values="count",
                    hole=0.4
                )
                st.plotly_chart(fig, width="stretch")
            else:
                st.info("No loan data available for this date range.")

        with col4:
            st.subheader("Loans by Branch")

            lb = pd.DataFrame(
                api_get("/analytics/loans/by-branch", start=s, end=e)
            )

            if not lb.empty:
                cols = [
                    c for c in ["APPROVED", "PENDING", "REJECTED"]
                    if c in lb.columns
                ]

                if cols:
                    fig = px.bar(
                        lb,
                        x="branch_name",
                        y=cols,
                        barmode="group"
                    )
                    st.plotly_chart(fig, width="stretch")
                else:
                    st.info("No loan status columns available.")
            else:
                st.info("No branch loan data available.")

        st.caption(
            f"Accounts: {acc['total_accounts']} | "
            f"Total balance: {rupees(acc['total_balance'])} | "
            f"Status: {acc['by_status']}"
        )

    except requests.exceptions.ConnectionError:
        st.error(
            "FastAPI backend is not running. "
            "Start the backend on port 8000."
        )

    except requests.exceptions.RequestException as ex:
        st.error(f"API request failed: {ex}")

    except Exception as ex:
        st.error(f"Dashboard error: {ex}")


# ================= TAB 2: REPORTS =================

with tab_report:

    st.subheader(f"Report: {s} → {e}")

    try:
        report = api_get(
            "/reports/date-range",
            start=s,
            end=e
        )

        st.write("**Cash Flow**")
        st.dataframe(
            pd.DataFrame([report["cash_flow"]]),
            width="stretch"
        )

        st.write("**Branch Business Volume**")

        rev_df = pd.DataFrame(report["branch_revenue"])
        st.dataframe(rev_df, width="stretch")

        st.write("**Loans**")
        st.json(report["loans"])

        st.download_button(
            "⬇️ Download Business Volume Report (CSV)",
            rev_df.to_csv(index=False),
            file_name=f"branch_business_volume_{s}_to_{e}.csv",
            mime="text/csv"
        )

    except requests.exceptions.ConnectionError:
        st.error("FastAPI backend is not running.")

    except requests.exceptions.RequestException as ex:
        st.error(f"Report API failed: {ex}")

    except Exception as ex:
        st.error(f"Report error: {ex}")


# ================= TAB 3: AI ASSISTANT =================

with tab_chat:

    st.subheader("Ask anything about bank data or policies")

    st.caption(
        "Try: Which branch has the highest business volume? "
        "What credit score is needed for auto loan approval?"
    )

    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.history = []

    for msg in st.session_state.history:
        st.chat_message(msg["role"]).markdown(msg["content"])

    if question := st.chat_input("Type your question..."):

        st.chat_message("user").markdown(question)

        st.session_state.history.append({
            "role": "user",
            "content": question
        })

        with st.spinner("Thinking..."):

            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    timeout=120,
                    json={
                        "question": question,
                        "session_id": st.session_state.session_id
                    }
                )

                response.raise_for_status()
                res = response.json()

                answer = (
                    f"{res['answer']}\n\n"
                    f"_🤖 Agent route: `{res.get('route')}`_"
                )

            except requests.exceptions.RequestException as ex:
                answer = f"Backend connection error: {ex}"

            except Exception as ex:
                answer = f"Chat error: {ex}"

        st.chat_message("assistant").markdown(answer)

        st.session_state.history.append({
            "role": "assistant",
            "content": answer
        })
