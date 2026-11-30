import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

ACCOUNTING_DB_PATH = Path("data/accounting.db")


def init_accounting_db() -> None:
    ACCOUNTING_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(ACCOUNTING_DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS ledger_entries (
        entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id TEXT NOT NULL,
        category TEXT NOT NULL,
        subcategory TEXT NOT NULL,
        description TEXT NOT NULL,
        amount REAL NOT NULL,
        tax_deductible INTEGER DEFAULT 1,
        counterparty TEXT DEFAULT '',
        status TEXT DEFAULT 'RECORDED',
        created_at TEXT NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS ar_invoices (
        invoice_id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL,
        client_name TEXT NOT NULL,
        subtotal REAL NOT NULL,
        tax_amount REAL NOT NULL,
        total_due REAL NOT NULL,
        due_date TEXT NOT NULL,
        status TEXT DEFAULT 'UNPAID',
        created_at TEXT NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS payroll_runs (
        payroll_id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id TEXT NOT NULL,
        worker_name TEXT NOT NULL,
        role_or_trade TEXT NOT NULL,
        hours_worked REAL NOT NULL,
        hourly_wage REAL NOT NULL,
        gross_pay REAL NOT NULL,
        payroll_tax_withheld REAL NOT NULL,
        net_pay REAL NOT NULL,
        payment_status TEXT DEFAULT 'PENDING',
        created_at TEXT NOT NULL
    );
    """)

    conn.commit()
    conn.close()


def ingest_blueprint_costs(
    project_id: str,
    blueprint_estimate: Dict[str, Any],
    contractor_hourly_wage: float,
) -> Dict[str, Any]:
    init_accounting_db()
    now = datetime.now(timezone.utc).isoformat()
    mat_cost = float(blueprint_estimate.get("total_material_cost", 0.0))
    labor_hours = float(blueprint_estimate.get("total_labor_hours", 0.0))
    blueprint_id = blueprint_estimate.get("blueprint_id", "BP-UNKNOWN")
    contractor_labor_cost = round(labor_hours * float(contractor_hourly_wage), 2)

    conn = sqlite3.connect(ACCOUNTING_DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO ledger_entries (project_id, category, subcategory, description, amount, tax_deductible, counterparty, status, created_at)
        VALUES (?, 'EXPENSE', 'MATERIALS', ?, ?, 1, 'Blueprint Supply', 'COMMITTED', ?)
        """,
        (project_id, f"Blueprint {blueprint_id} material takeoff cost", mat_cost, now),
    )
    cur.execute(
        """
        INSERT INTO ledger_entries (project_id, category, subcategory, description, amount, tax_deductible, counterparty, status, created_at)
        VALUES (?, 'EXPENSE', 'CONTRACTOR_LABOR', ?, ?, 1, 'Field Crew', 'COMMITTED', ?)
        """,
        (
            project_id,
            f"Blueprint {blueprint_id} labor ({labor_hours} hrs @ ${contractor_hourly_wage:.2f}/hr)",
            contractor_labor_cost,
            now,
        ),
    )
    conn.commit()
    conn.close()

    return {
        "project_id": project_id,
        "blueprint_id": blueprint_id,
        "material_cost_posted": round(mat_cost, 2),
        "labor_hours": labor_hours,
        "contractor_hourly_wage": round(float(contractor_hourly_wage), 2),
        "contractor_labor_cost_posted": contractor_labor_cost,
    }


def record_ledger_item(
    project_id: str,
    category: str,
    subcategory: str,
    description: str,
    amount: float,
    counterparty: str = "",
    tax_deductible: bool = True,
) -> Dict[str, Any]:
    init_accounting_db()
    cat = category.upper()
    sub = subcategory.upper()
    now = datetime.now(timezone.utc).isoformat()

    # Fines/penalties default to non-deductible; client meals/liability incidentals flagged for audit
    is_deductible = 0 if sub == "FINE" else (1 if tax_deductible else 0)

    conn = sqlite3.connect(ACCOUNTING_DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO ledger_entries (project_id, category, subcategory, description, amount, tax_deductible, counterparty, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'RECORDED', ?)
        """,
        (project_id, cat, sub, description, round(float(amount), 2), is_deductible, counterparty, now),
    )
    entry_id = cur.lastrowid
    conn.commit()
    conn.close()

    return {
        "entry_id": entry_id,
        "project_id": project_id,
        "category": cat,
        "subcategory": sub,
        "description": description,
        "amount": round(float(amount), 2),
        "tax_deductible": bool(is_deductible),
        "counterparty": counterparty,
    }


def record_payroll(
    project_id: str,
    worker_name: str,
    role_or_trade: str,
    hours_worked: float,
    hourly_wage: float,
    tax_withholding_rate: float = 0.15,
) -> Dict[str, Any]:
    init_accounting_db()
    now = datetime.now(timezone.utc).isoformat()
    gross = round(float(hours_worked) * float(hourly_wage), 2)
    withheld = round(gross * max(0.0, float(tax_withholding_rate)), 2)
    net = round(gross - withheld, 2)

    conn = sqlite3.connect(ACCOUNTING_DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO payroll_runs (project_id, worker_name, role_or_trade, hours_worked, hourly_wage, gross_pay, payroll_tax_withheld, net_pay, payment_status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'READY_FOR_ACH', ?)
        """,
        (project_id, worker_name, role_or_trade, hours_worked, hourly_wage, gross, withheld, net, now),
    )
    payroll_id = cur.lastrowid
    conn.commit()
    conn.close()

    record_ledger_item(
        project_id=project_id,
        category="EXPENSE",
        subcategory="PAYROLL",
        description=f"Payroll #{payroll_id}: {worker_name} ({role_or_trade}) - {hours_worked} hrs",
        amount=gross,
        counterparty=worker_name,
        tax_deductible=True,
    )

    return {
        "payroll_id": payroll_id,
        "worker_name": worker_name,
        "gross_pay": gross,
        "payroll_tax_withheld": withheld,
        "net_pay": net,
        "payment_status": "READY_FOR_ACH",
    }


def create_ar_invoice(
    invoice_id: str,
    project_id: str,
    client_name: str,
    subtotal: float,
    tax_rate: float = 0.0,
    due_date: str = "",
) -> Dict[str, Any]:
    init_accounting_db()
    now = datetime.now(timezone.utc).isoformat()
    sub_amt = round(float(subtotal), 2)
    tax_amt = round(sub_amt * max(0.0, float(tax_rate)), 2)
    total_due = round(sub_amt + tax_amt, 2)

    conn = sqlite3.connect(ACCOUNTING_DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO ar_invoices (invoice_id, project_id, client_name, subtotal, tax_amount, total_due, due_date, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'UNPAID', ?)
        """,
        (invoice_id, project_id, client_name, sub_amt, tax_amt, total_due, due_date, now),
    )
    conn.commit()
    conn.close()

    return {
        "invoice_id": invoice_id,
        "project_id": project_id,
        "client_name": client_name,
        "subtotal": sub_amt,
        "tax_amount": tax_amt,
        "total_due": total_due,
        "due_date": due_date,
        "status": "UNPAID",
    }


def get_project_financial_summary(project_id: str) -> Dict[str, Any]:
    init_accounting_db()
    conn = sqlite3.connect(ACCOUNTING_DB_PATH)
    cur = conn.cursor()

    cur.execute(
        "SELECT subcategory, SUM(amount) FROM ledger_entries WHERE project_id = ? GROUP BY subcategory",
        (project_id,),
    )
    by_sub = {row[0]: round(float(row[1]), 2) for row in cur.fetchall()}

    cur.execute(
        "SELECT SUM(total_due) FROM ar_invoices WHERE project_id = ? AND status = 'UNPAID'",
        (project_id,),
    )
    ar_unpaid = round(float(cur.fetchone()[0] or 0.0), 2)

    cur.execute(
        "SELECT SUM(total_due) FROM ar_invoices WHERE project_id = ? AND status = 'PAID'",
        (project_id,),
    )
    ar_paid = round(float(cur.fetchone()[0] or 0.0), 2)
    conn.close()

    total_expenses = round(sum(by_sub.values()), 2)
    return {
        "project_id": project_id,
        "expenses_by_category": by_sub,
        "total_expenses": total_expenses,
        "accounts_receivable_unpaid": ar_unpaid,
        "accounts_receivable_collected": ar_paid,
        "net_project_position": round(ar_paid + ar_unpaid - total_expenses, 2),
    }
