import os
import json
import sqlite3
import urllib.request
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any

PLAID_DB_PATH = Path("data/plaid_accounts.db")

PLAID_HOSTS = {
    "sandbox": "https://sandbox.plaid.com",
    "development": "https://development.plaid.com",
    "production": "https://production.plaid.com",
}


def init_plaid_db() -> None:
    PLAID_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(PLAID_DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS linked_bank_accounts (
        binding_id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_user TEXT NOT NULL,
        institution_name TEXT NOT NULL,
        account_id TEXT NOT NULL UNIQUE,
        account_mask TEXT DEFAULT '',
        access_token TEXT NOT NULL,
        auto_pay_enabled INTEGER DEFAULT 0,
        max_single_payment REAL DEFAULT 5000.0,
        created_at TEXT NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS automated_payments (
        payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_id TEXT NOT NULL,
        project_id TEXT NOT NULL,
        recipient_name TEXT NOT NULL,
        payment_type TEXT NOT NULL,
        amount REAL NOT NULL,
        plaid_transfer_id TEXT NOT NULL,
        status TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """)

    conn.commit()
    conn.close()


def _plaid_post(endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    env = os.getenv("PLAID_ENV", "sandbox").lower()
    base_url = PLAID_HOSTS.get(env, PLAID_HOSTS["sandbox"])
    body = {
        "client_id": os.getenv("PLAID_CLIENT_ID", ""),
        "secret": os.getenv("PLAID_SECRET", ""),
        **payload,
    }
    req = urllib.request.Request(
        url=f"{base_url}{endpoint}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def create_plaid_link_token(owner_user: str) -> Dict[str, Any]:
    if not os.getenv("PLAID_CLIENT_ID") or not os.getenv("PLAID_SECRET"):
        return {
            "status": "config_required",
            "message": "Set PLAID_CLIENT_ID and PLAID_SECRET environment variables to launch Plaid Link.",
        }
    return _plaid_post(
        "/link/token/create",
        {
            "user": {"client_user_id": owner_user},
            "client_name": "MunicipalResources / Annon Accounting",
            "products": ["auth", "transfer"],
            "country_codes": ["US"],
            "language": "en",
        },
    )


def bind_plaid_bank_account(
    owner_user: str,
    public_token: str,
    account_id: str,
    institution_name: str = "Linked Bank",
    account_mask: str = "0000",
    auto_pay_enabled: bool = True,
    max_single_payment: float = 5000.0,
) -> Dict[str, Any]:
    init_plaid_db()
    now = datetime.now(timezone.utc).isoformat()

    if os.getenv("PLAID_CLIENT_ID") and os.getenv("PLAID_SECRET"):
        exchange_res = _plaid_post("/item/public_token/exchange", {"public_token": public_token})
        access_token = exchange_res["access_token"]
    else:
        access_token = f"sandbox-access-token-{account_id}"

    conn = sqlite3.connect(PLAID_DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO linked_bank_accounts
        (owner_user, institution_name, account_id, account_mask, access_token, auto_pay_enabled, max_single_payment, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            owner_user,
            institution_name,
            account_id,
            account_mask,
            access_token,
            1 if auto_pay_enabled else 0,
            float(max_single_payment),
            now,
        ),
    )
    conn.commit()
    conn.close()

    return {
        "status": "bound",
        "owner_user": owner_user,
        "institution_name": institution_name,
        "account_id": account_id,
        "account_mask": account_mask,
        "auto_pay_enabled": bool(auto_pay_enabled),
        "max_single_payment": float(max_single_payment),
    }


def execute_automated_payment(
    account_id: str,
    project_id: str,
    recipient_name: str,
    payment_type: str,
    amount: float,
    description: str = "Project disbursement",
) -> Dict[str, Any]:
    init_plaid_db()
    amt = round(float(amount), 2)
    if amt <= 0:
        raise ValueError("Payment amount must be greater than zero.")

    conn = sqlite3.connect(PLAID_DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT access_token, auto_pay_enabled, max_single_payment FROM linked_bank_accounts WHERE account_id = ?",
        (account_id,),
    )
    row = cur.fetchone()
    if not row:
        conn.close()
        raise ValueError(f"No linked Plaid bank account found for account_id '{account_id}'.")

    access_token, auto_pay_enabled, max_limit = row
    if not auto_pay_enabled:
        conn.close()
        return {
            "status": "blocked",
            "reason": "Automated payments are currently disabled on this linked bank account.",
        }
    if amt > float(max_limit):
        conn.close()
        return {
            "status": "blocked",
            "reason": f"Amount ${amt:.2f} exceeds account single-payment cap of ${float(max_limit):.2f}.",
        }

    now = datetime.now(timezone.utc).isoformat()
    if os.getenv("PLAID_CLIENT_ID") and os.getenv("PLAID_SECRET"):
        auth_res = _plaid_post(
            "/transfer/authorization/create",
            {
                "access_token": access_token,
                "account_id": account_id,
                "type": "credit",
                "network": "ach",
                "amount": f"{amt:.2f}",
                "ach_class": "ccd",
                "user": {"legal_name": recipient_name},
            },
        )
        auth_id = auth_res["authorization"]["id"]
        transfer_res = _plaid_post(
            "/transfer/create",
            {
                "access_token": access_token,
                "account_id": account_id,
                "authorization_id": auth_id,
                "description": description[:15],
            },
        )
        transfer_id = transfer_res["transfer"]["id"]
        tx_status = transfer_res["transfer"]["status"]
    else:
        transfer_id = f"sim_ach_{int(datetime.now(timezone.utc).timestamp())}"
        tx_status = "AUTHORIZED_AND_QUEUED"

    cur.execute(
        """
        INSERT INTO automated_payments (account_id, project_id, recipient_name, payment_type, amount, plaid_transfer_id, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (account_id, project_id, recipient_name, payment_type.upper(), amt, transfer_id, tx_status, now),
    )
    conn.commit()
    conn.close()

    return {
        "status": "submitted",
        "plaid_transfer_id": transfer_id,
        "transfer_status": tx_status,
        "account_id": account_id,
        "recipient_name": recipient_name,
        "payment_type": payment_type.upper(),
        "amount": amt,
    }
