# Integration check inside scripts/deploy/api.py before final execution
legal_check = evaluate_legal_library(
    action=req.action,
    module=req.module,
    content=req.content,
    subject_filter=req.subject_filter,
    spatial_3d=req.spatial_3d,
    legal_mode=req.legal_mode,
    legal_rules=load_legal_rules(REPO_CFG["local_legal_cache"]),
)

if legal_check["blocked"]:
    return {
        "status": "legal_restricted",
        "repo_topology": REPO_CFG,
        "legal": legal_check,
    }
