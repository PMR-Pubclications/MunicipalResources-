from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

EntryType = Literal["AP", "AR"]
MaintStatus = Literal["open", "in_progress", "resolved", "deferred"]

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS ledger_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_type TEXT NOT NULL CHECK (entry_type IN ('AP', 'AR')),
    counterparty TEXT NOT NULL,
    reference_code TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'paid', 'overdue', 'void')),
    due_date TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS inventory_items (
    sku TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0,
    reorder_point INTEGER NOT NULL DEFAULT 0,
    unit_cost_cents INTEGER NOT NULL DEFAULT 0 CHECK (unit_cost_cents >= 0),
    updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS labor_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id TEXT NOT NULL,
    division TEXT NOT NULL,
    work_date TEXT NOT NULL,
    hours REAL NOT NULL CHECK (hours > 0),
    rate_cents INTEGER NOT NULL DEFAULT 0 CHECK (rate_cents >= 0),
    task_ref TEXT NOT NULL DEFAULT '',
    created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS maintenance_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_code TEXT UNIQUE NOT NULL,
    location TEXT NOT NULL,
    category TEXT NOT NULL,
    priority INTEGER NOT NULL DEFAULT 3 CHECK (priority BETWEEN 1 AND 5),
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved', 'deferred')),
    summary TEXT NOT NULL,
    estimated_cost_cents INTEGER NOT NULL DEFAULT 0 CHECK (estimated_cost_cents >= 0),
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
);
"""


@dataclass(frozen=True)
class KarenOfficeAssistant:
    db_path: Path

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.executescript(SCHEMA_SQL)
        return conn

    def add_ledger_entry(
        self,
        entry_type: EntryType,
        counterparty: str,
        reference_code: str,
        amount_cents: int,
        due_date: str,
        notes: str = "",
    ) -> int:
        now = int(time.time())
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO ledger_entries
                    (entry_type, counterparty, reference_code, amount_cents, status, due_date, notes, created_at)
                VALUES (?, ?, ?, ?, 'open', ?, ?, ?)
                """,
                (entry_type, counterparty, reference_code, amount_cents, due_date, notes, now),
            )
            return int(cur.lastrowid)

    def upsert_inventory(
        self,
        sku: str,
        name: str,
        category: str,
        delta_qty: int,
        reorder_point: int,
        unit_cost_cents: int,
    ) -> None:
        now = int(time.time())
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO inventory_items
                    (sku, name, category, quantity, reorder_point, unit_cost_cents, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(sku) DO UPDATE SET
                    name = excluded.name,
                    category = excluded.category,
                    quantity = inventory_items.quantity + excluded.quantity,
                    reorder_point = excluded.reorder_point,
                    unit_cost_cents = excluded.unit_cost_cents,
                    updated_at = excluded.updated_at
                """,
                (sku, name, category, delta_qty, reorder_point, unit_cost_cents, now),
            )

    def log_labor(
        self,
        worker_id: str,
        division: str,
        work_date: str,
        hours: float,
        rate_cents: int = 0,
        task_ref: str = "",
    ) -> int:
        now = int(time.time())
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO labor_logs
                    (worker_id, division, work_date, hours, rate_cents, task_ref, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (worker_id, division, work_date, hours, rate_cents, task_ref, now),
            )
            return int(cur.lastrowid)

    def open_maintenance(
        self,
        ticket_code: str,
        location: str,
        category: str,
        summary: str,
        priority: int = 3,
        estimated_cost_cents: int = 0,
    ) -> int:
        now = int(time.time())
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO maintenance_requests
                    (ticket_code, location, category, priority, status, summary, estimated_cost_cents, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'open', ?, ?, ?, ?)
                """,
                (ticket_code, location, category, priority, summary, estimated_cost_cents, now, now),
            )
            return int(cur.lastrowid)

    def audit_summary(self) -> dict:
        """Read-only reconciliation snapshot (no mutation)."""
        with self.connect() as conn:
            ap_open = conn.execute(
                "SELECT COALESCE(SUM(amount_cents), 0) AS total FROM ledger_entries WHERE entry_type='AP' AND status='open'"
            ).fetchone()["total"]
            ar_open = conn.execute(
                "SELECT COALESCE(SUM(amount_cents), 0) AS total FROM ledger_entries WHERE entry_type='AR' AND status='open'"
            ).fetchone()["total"]
            low_stock = [
                dict(r)
                for r in conn.execute(
                    "SELECT sku, name, quantity, reorder_point FROM inventory_items WHERE quantity <= reorder_point ORDER BY sku"
                ).fetchall()
            ]
            labor_totals = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT division,
                           ROUND(SUM(hours), 2) AS total_hours,
                           SUM(CAST(ROUND(hours * rate_cents) AS INTEGER)) AS labor_cost_cents
                    FROM labor_logs
                    GROUP BY division
                    ORDER BY division
                    """
                ).fetchall()
            ]
            maint_backlog = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT status, COUNT(*) AS tickets, COALESCE(SUM(estimated_cost_cents), 0) AS est_cost_cents
                    FROM maintenance_requests
                    GROUP BY status
                    ORDER BY status
                    """
                ).fetchall()
            ]

        return {
            "ap_open_cents": ap_open,
            "ar_open_cents": ar_open,
            "net_open_cents": ar_open - ap_open,
            "low_stock_items": low_stock,
            "labor_by_division": labor_totals,
            "maintenance_backlog": maint_backlog,
        }

    def export_ledger_csv(self, out_csv: Path) -> None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM ledger_entries ORDER BY id").fetchall()
        if not rows:
            out_csv.write_text("", encoding="utf-8")
            return
        with out_csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            for r in rows:
                writer.writerow(dict(r))


def main() -> None:
    parser = argparse.ArgumentParser(description="Karen: Local-first AP/AR, inventory, labor, and maintenance ledger.")
    parser.add_argument("--db", type=Path, default=Path("data/karen_office.sqlite3"))
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ledger = sub.add_parser("ledger-add")
    p_ledger.add_argument("--type", required=True, choices=["AP", "AR"])
    p_ledger.add_argument("--party", required=True)
    p_ledger.add_argument("--ref", required=True)
    p_ledger.add_argument("--cents", type=int, required=True)
    p_ledger.add_argument("--due", required=True, help="YYYY-MM-DD")
    p_ledger.add_argument("--notes", default="")

    p_inv = sub.add_parser("inv-add")
    p_inv.add_argument("--sku", required=True)
    p_inv.add_argument("--name", required=True)
    p_inv.add_argument("--category", required=True)
    p_inv.add_argument("--delta", type=int, required=True)
    p_inv.add_argument("--reorder", type=int, default=5)
    p_inv.add_argument("--cost-cents", type=int, default=0)

    p_labor = sub.add_parser("labor-add")
    p_labor.add_argument("--worker", required=True)
    p_labor.add_argument("--division", required=True)
    p_labor.add_argument("--date", required=True, help="YYYY-MM-DD")
    p_labor.add_argument("--hours", type=float, required=True)
    p_labor.add_argument("--rate-cents", type=int, default=0)
    p_labor.add_argument("--task", default="")

    p_maint = sub.add_parser("maint-add")
    p_maint.add_argument("--ticket", required=True)
    p_maint.add_argument("--location", required=True)
    p_maint.add_argument("--category", required=True)
    p_maint.add_argument("--summary", required=True)
    p_maint.add_argument("--priority", type=int, default=3)
    p_maint.add_argument("--est-cents", type=int, default=0)

    sub.add_parser("summary")

    p_csv = sub.add_parser("export-csv")
    p_csv.add_argument("--out", type=Path, required=True)

    args = parser.parse_args()
    karen = KarenOfficeAssistant(db_path=args.db)

    if args.cmd == "ledger-add":
        row_id = karen.add_ledger_entry(args.type, args.party, args.ref, args.cents, args.due, args.notes)
        print(json.dumps({"ledger_id": row_id}))
    elif args.cmd == "inv-add":
        karen.upsert_inventory(args.sku, args.name, args.category, args.delta, args.reorder, args.cost_cents)
        print(json.dumps({"sku": args.sku, "status": "updated"}))
    elif args.cmd == "labor-add":
        row_id = karen.log_labor(args.worker, args.division, args.date, args.hours, args.rate_cents, args.task)
        print(json.dumps({"labor_id": row_id}))
    elif args.cmd == "maint-add":
        row_id = karen.open_maintenance(args.ticket, args.location, args.category, args.summary, args.priority, args.est_cents)
        print(json.dumps({"maintenance_id": row_id}))
    elif args.cmd == "summary":
        print(json.dumps(karen.audit_summary(), indent=2))
    elif args.cmd == "export-csv":
        karen.export_ledger_csv(args.out)
        print(json.dumps({"exported": str(args.out)}))


if __name__ == "__main__":
    main()
