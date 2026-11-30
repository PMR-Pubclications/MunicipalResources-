from typing import Dict, Any, Optional
from fastapi import APIRouter
from pydantic import BaseModel

from scripts.models.accounting_engine import (
    ingest_blueprint_costs,
    record_ledger_item,
    record_payroll,
    create_ar_invoice,
    get_project_financial_summary,
)
from scripts.utils.plaid_connector import (
    create_plaid_link_token,
    bind_plaid_bank_account,
    execute_automated_payment,
)

router = APIRouter(prefix="/api/v1/accounting", tags=["Project Accounting & Plaid"])


class BlueprintSyncRequest(BaseModel):
    project_id: str
    blueprint_estimate: Dict[str, Any]
    contractor_hourly_wage: float


class LedgerEntryRequest(BaseModel):
    project_id: str
    category: str = "EXPENSE"
    subcategory: str  # INCIDENTAL_CLIENT_LUNCH, LIABILITY, TAX, FINE, MATERIALS, OTHER
    description: str
    amount: float
    counterparty: str = ""
    tax_deductible: bool = True


class PayrollRequest(BaseModel):
    project_id: str
    worker_name: str
    role_or_trade: str
    hours_worked: float
    hourly_wage: float
    tax_withholding_rate: float = 0.15


class InvoiceRequest(BaseModel):
    invoice_id: str
    project_id: str
    client_name: str
    subtotal: float
    tax_rate: float = 0.0
    due_date: str = ""


class PlaidBindRequest(BaseModel):
    owner_user: str
    public_token: str
    account_id: str
    institution_name: str = "Linked Bank"
    account_mask: str = "0000"
    auto_pay_enabled: bool = True
    max_single_payment: float = 5000.0


class AutoPayRequest(BaseModel):
    account_id: str
    project_id: str
    recipient_name: str
    payment_type: str  # PAYROLL, SUPPLIER, TAX, FINE, CONTRACTOR
    amount: float
    description: str = "Project payment"


@router.post("/sync-blueprint")
def sync_blueprint(req: BlueprintSyncRequest):
    return {"status": "ok", "result": ingest_blueprint_costs(req.project_id, req.blueprint_estimate, req.contractor_hourly_wage)}


@router.post("/ledger")
def add_ledger(req: LedgerEntryRequest):
    res = record_ledger_item(
        project_id=req.project_id,
        category=req.category,
        subcategory=req.subcategory,
        description=req.description,
        amount=req.amount,
        counterparty=req.counterparty,
        tax_deductible=req.tax_deductible,
    )
    return {"status": "ok", "entry": res, "summary": get_project_financial_summary(req.project_id)}


@router.post("/payroll")
def add_payroll(req: PayrollRequest):
    res = record_payroll(
        project_id=req.project_id,
        worker_name=req.worker_name,
        role_or_trade=req.role_or_trade,
        hours_worked=req.hours_worked,
        hourly_wage=req.hourly_wage,
        tax_withholding_rate=req.tax_withholding_rate,
    )
    return {"status": "ok", "payroll": res, "summary": get_project_financial_summary(req.project_id)}


@router.post("/invoice")
def add_invoice(req: InvoiceRequest):
    res = create_ar_invoice(
        invoice_id=req.invoice_id,
        project_id=req.project_id,
        client_name=req.client_name,
        subtotal=req.subtotal,
        tax_rate=req.tax_rate,
        due_date=req.due_date,
    )
    return {"status": "ok", "invoice": res, "summary": get_project_financial_summary(req.project_id)}


@router.get("/summary/{project_id}")
def project_summary(project_id: str):
    return {"status": "ok", "summary": get_project_financial_summary(project_id)}


@router.post("/plaid/link-token")
def plaid_link_token(owner_user: str):
    return create_plaid_link_token(owner_user)


@router.post("/plaid/bind")
def plaid_bind(req: PlaidBindRequest):
    return bind_plaid_bank_account(**req.model_dump())


@router.post("/plaid/autopay")
def plaid_autopay(req: AutoPayRequest):
    try:
        tx = execute_automated_payment(**req.model_dump())
        return {"status": "ok", "payment": tx}
    except Exception as exc:
        return {"status": "error", "message": str(exc)}
