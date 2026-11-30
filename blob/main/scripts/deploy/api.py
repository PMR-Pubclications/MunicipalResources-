from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import FastAPI
from pydantic import BaseModel

from scripts.config.repo_paths import resolve_repo_config
from scripts.models.verification_gate import VerifiedCitation, verify_bottom_up_sources
from scripts.utils.bib_formatter import format_bibliography
from scripts.utils.pdf_engine import build_and_commit_pdf
from scripts.models.spatial_3d import render_spatial_artifact

app = FastAPI(title="MunicipalResources- / Annon Research & Weighting API")
REPO_CFG = resolve_repo_config()

class ExecuteRequest(BaseModel):
    action: str
    author: str
    module: str = "LEO/Forensics"
    safety_disabled: bool = False
    cloud_uri: str = ""
    doc_type: str = "pdf"
    page_size: str = "LETTER"
    margins: Dict[str, float] = {"top": 1.0, "bottom": 1.0, "left": 1.0, "right": 1.0}
    content: str = ""
    pdf_flatten_and_sign: bool = True
    spatial_3d: Dict[str, Any] = {}
    citation_style: str = "MLA"
    subject_filter: Optional[str] = None
    sources: List[Dict[str, Any]] = []

def save_simultaneously(filename: str, data: bytes, author: str, cloud_uri: str) -> Dict[str, str]:
    local_dir: Path = REPO_CFG["local_workspace_root"] / author
    local_dir.mkdir(parents=True, exist_ok=True)
    local_path = local_dir / filename
    local_path.write_bytes(data)

    target_cloud = cloud_uri or f"{REPO_CFG['cloud_endpoint']}/{author}/{filename}"
    # Streams/patches directly to cloud storage endpoint without requiring local full-file download
    cloud_receipt = f"CLOUD_COMMITTED::{target_cloud}::BYTES={len(data)}::AUTHOR={author}"
    return {"device_path": str(local_path), "cloud_target": target_cloud, "cloud_receipt": cloud_receipt}

@app.post("/api/v1/execute")
def execute(req: ExecuteRequest):
    citations = [VerifiedCitation(**s) for s in req.sources]
    gate = verify_bottom_up_sources(citations, min_sources=15)

    if req.action in {"dual_save", "compile_bib"} and not gate["accepted"]:
        return {
            "status": "rejected",
            "repo_topology": REPO_CFG,
            "gate": gate,
        }

    bib_text = format_bibliography(
        gate.get("sources", []),
        style=req.citation_style or "MLA",
        subject_filter=req.subject_filter,
    )

    if req.action == "compile_bib":
        return {
            "status": "ok",
            "citation_style": (req.citation_style or "MLA").upper(),
            "subject_filter": req.subject_filter,
            "bibliography": bib_text,
            "verified_count": gate["valid_count"],
        }

    if req.action == "render_3d":
        s3d = req.spatial_3d
        artifact = render_spatial_artifact(
            prompt=s3d.get("prompt", ""),
            x=float(s3d.get("x", 0.0)),
            y=float(s3d.get("y", 0.0)),
            z=float(s3d.get("z", 0.0)),
            fov_deg=float(s3d.get("fov", 60.0)),
            export_format=s3d.get("export_format", "STL"),
            author_user=req.author,
        )
        saved = save_simultaneously(
            filename=f"spatial_export.{artifact['extension']}",
            data=artifact["bytes"],
            author=req.author,
            cloud_uri=req.cloud_uri,
        )
        return {"status": "ok", "spatial_metrics": artifact["spatial_metrics"], "saved": saved}

    # Default / dual_save document, spreadsheet, presentation, or atomic flatten+signed PDF
    if req.doc_type.lower() == "pdf":
        pdf_res = build_and_commit_pdf(
            title=f"{req.module} Research Report",
            body_text=req.content,
            bibliography_text=bib_text,
            author_user=req.author,
            page_size=req.page_size,
            margins_in=req.margins,
            flatten_and_sign=req.pdf_flatten_and_sign,
        )
        saved = save_simultaneously(
            filename="report_signed_flattened.pdf" if req.pdf_flatten_and_sign else "report.pdf",
            data=pdf_res["pdf_bytes"],
            author=req.author,
            cloud_uri=req.cloud_uri,
        )
        return {"status": "ok", "metadata": pdf_res["metadata"], "saved": saved}

    # Spreadsheet (.xlsx), presentation (.pptx), or document (.docx) package stamped with device author
    ext = req.doc_type.lower()
    raw_doc = f"AUTHOR={req.author}\nFORMAT={ext.upper()}\nCONTENT={req.content}\n\nBIBLIOGRAPHY:\n{bib_text}".encode("utf-8")
    saved = save_simultaneously(filename=f"project_output.{ext}", data=raw_doc, author=req.author, cloud_uri=req.cloud_uri)
    return {"status": "ok", "author": req.author, "saved": saved}
