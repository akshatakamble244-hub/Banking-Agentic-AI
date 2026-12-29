
"""
Banking AI Project - Analytics Service
MySQL + Pandas
Uses existing banking_db database schema.
"""

import pandas as pd
from app.db import run_query


# ==================================================
# 1. READ TRANSACTIONS
# ==================================================

def _read_transactions(start=None, end=None, branch_id=None):

    sql = """
        SELECT
            t.transaction_id,
            t.account_id,
            t.transaction_date,
            t.transaction_type,
            t.amount,
            a.branch_id
        FROM transactions t
        JOIN accounts a
            ON t.account_id = a.account_id
        WHERE 1=1
    """

    params = {}

    if start:
        sql += " AND t.transaction_date >= :start"
        params["start"] = start

    if end:
        sql += " AND t.transaction_date <= :end"
        params["end"] = end

    if branch_id:
        sql += " AND a.branch_id = :branch_id"
        params["branch_id"] = branch_id

    df = run_query(
        sql,
        params,
        date_cols=["transaction_date"]
    )

    if not df.empty:
        df["amount"] = df["amount"].astype(float)

    return df


# ==================================================
# 2. READ LOANS
# ==================================================

def _read_loans(start=None, end=None):

    sql = "SELECT * FROM loans WHERE 1=1"

    params = {}

    if start:
        sql += " AND issued_on >= :start"
        params["start"] = start

    if end:
        sql += " AND issued_on <= :end"
        params["end"] = end

    df = run_query(
        sql,
        params,
        date_cols=["issued_on"]
    )

    if not df.empty:
        df["principal_amount"] = (
            df["principal_amount"].astype(float)
        )

        df["outstanding_amount"] = (
            df["outstanding_amount"].astype(float)
        )

    return df


# ==================================================
# 3. ADD BRANCH NAME
# ==================================================

def _add_branch_name(df):

    if df.empty:
        return df

    branches = run_query(
        "SELECT branch_id, branch_name FROM branches"
    )

    return df.merge(
        branches,
        on="branch_id",
        how="left"
    )


# ==================================================
# 4. ACCOUNTS SUMMARY
# ==================================================

def accounts_summary():

    acc = run_query(
        """
        SELECT
            account_type,
            balance,
            account_status
        FROM accounts
        """
    )

    return {
        "total_accounts": int(len(acc)),

        "total_balance": float(
            acc["balance"].astype(float).sum()
        ),

        "by_status": (
            acc["account_status"].value_counts().to_dict()
        ),

        "by_type": (
            acc["account_type"].value_counts().to_dict()
        ),
    }


# ==================================================
# 5. ACCOUNT DETAILS
# ==================================================

def account_details(account_id: str):

    df = run_query(
        "SELECT * FROM accounts WHERE account_id = :id",
        {"id": account_id}
    )

    if df.empty:
        return {
            "error": f"Account {account_id} not found"
        }

    return df.astype(str).to_dict(
        orient="records"
    )[0]


# ==================================================
# 6. INCOMING VS OUTGOING
# ==================================================

def incoming_outgoing(start=None, end=None, branch_id=None):

    txn = _read_transactions(
        start,
        end,
        branch_id
    )

    if txn.empty:
        return {
            "incoming": 0,
            "outgoing": 0,
            "net_flow": 0,
            "transaction_count": 0
        }

    incoming = float(
        txn.loc[
            txn["transaction_type"] == "DEPOSIT",
            "amount"
        ].sum()
    )

    outgoing = float(
        txn.loc[
            txn["transaction_type"] == "WITHDRAWAL",
            "amount"
        ].sum()
    )

    return {
        "incoming": incoming,
        "outgoing": outgoing,
        "net_flow": incoming - outgoing,
        "transaction_count": int(len(txn))
    }


# ==================================================
# 7. MONTHLY CASH FLOW
# ==================================================

def monthly_cash_flow(start=None, end=None):

    txn = _read_transactions(start, end)

    if txn.empty:
        return []

    txn["month"] = (
        txn["transaction_date"].dt.strftime("%Y-%m")
    )

    pivot = txn.pivot_table(
        index="month",
        columns="transaction_type",
        values="amount",
        aggfunc="sum",
        fill_value=0
    ).reset_index()

    pivot = pivot.rename(
        columns={
            "DEPOSIT": "incoming",
            "WITHDRAWAL": "outgoing"
        }
    )

    return pivot.to_dict(
        orient="records"
    )


# ==================================================
# 8. BRANCH BUSINESS VOLUME
# ==================================================

def branch_revenue(start=None, end=None):

    txn = _read_transactions(start, end)

    loans = _read_loans(start, end)

    # Transaction summary

    if not txn.empty:

        txn_summary = (
            txn.groupby("branch_id")["amount"]
            .sum()
            .rename("transaction_volume")
        )

    else:

        txn_summary = pd.Series(
            dtype=float,
            name="transaction_volume"
        )

    # Loan summary

    if not loans.empty:

        accounts = run_query(
            """
            SELECT account_id, branch_id
            FROM accounts
            """
        )

        loan_data = loans.merge(
            accounts,
            on="account_id",
            how="left"
        )

        loan_summary = (
            loan_data.groupby("branch_id")[
                "principal_amount"
            ]
            .sum()
            .rename("loan_principal")
        )

    else:

        loan_summary = pd.Series(
            dtype=float,
            name="loan_principal"
        )

    # Handle empty data safely

    if txn_summary.empty and loan_summary.empty:
        return []

    # Combine summaries

    df = pd.concat(
        [txn_summary, loan_summary],
        axis=1
    ).fillna(0)

    df.index.name = "branch_id"

    df = df.reset_index()

    # Calculate business volume

    df["total_business_volume"] = (
        df["transaction_volume"]
        + df["loan_principal"]
    )

    # Add branch names

    df = _add_branch_name(df)

    # Sort highest business volume first

    df = df.sort_values(
        "total_business_volume",
        ascending=False
    )

    return df.round(2).to_dict(
        orient="records"
    )


# ==================================================
# 9. LOAN SUMMARY
# ==================================================

def loan_summary(start=None, end=None):

    loans = _read_loans(start, end)

    if loans.empty:
        return {
            "total_applications": 0,
            "by_status": {},
            "approval_rate_pct": 0,
            "approved_amount": 0,
            "approved_by_type": {}
        }

    approved = loans[
        loans["loan_status"] == "APPROVED"
    ]

    return {

        "total_applications": int(len(loans)),

        "by_status": (
            loans["loan_status"].value_counts().to_dict()
        ),

        "approval_rate_pct": round(
            len(approved) / len(loans) * 100,
            2
        ),

        "approved_amount": float(
            approved["principal_amount"].sum()
        ),

        "approved_by_type": (
            approved.groupby("loan_type")[
                "principal_amount"
            ]
            .sum()
            .to_dict()
        )
    }


# ==================================================
# 10. LOANS BY BRANCH
# ==================================================

def loans_by_branch(start=None, end=None):

    loans = _read_loans(start, end)

    if loans.empty:
        return []

    accounts = run_query(
        """
        SELECT account_id, branch_id
        FROM accounts
        """
    )

    loans = loans.merge(
        accounts,
        on="account_id",
        how="left"
    )

    df = loans.pivot_table(
        index="branch_id",
        columns="loan_status",
        values="loan_id",
        aggfunc="count",
        fill_value=0
    ).reset_index()

    df = _add_branch_name(df)

    return df.to_dict(
        orient="records"
    )


# ==================================================
# 11. DATE RANGE REPORT
# ==================================================

def date_range_report(start, end):

    return {

        "period": {
            "start": start,
            "end": end
        },

        "cash_flow": incoming_outgoing(
            start,
            end
        ),

        "branch_revenue": branch_revenue(
            start,
            end
        ),

        "loans": loan_summary(
            start,
            end
        )
    }
