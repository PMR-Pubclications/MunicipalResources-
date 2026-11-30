import os
from pathlib import Path

def resolve_repo_config() -> dict:
    org = os.getenv("PMR_ORG", "PMR-Pubclications")
    legacy_owner = os.getenv("LEGACY_OWNER", "Tole1775")
    active_owner = os.getenv("MUNICIPAL_REPO_OWNER", org)
    fallback_owner = legacy_owner if active_owner == org else org

    return {
        "primary_research_repo": f"https://github.com/{active_owner}/MunicipalResources-/tree/main",
        "fallback_research_repo": f"https://github.com/{fallback_owner}/MunicipalResources-/tree/main",
        "annon_os_repo": f"https://github.com/{org}/AnnonOS/tree/main",
        "trust_main_annon_module": f"https://github.com/{org}/Trust-Main/tree/main/modules%2FAnnon",
        "audio_video_engine_repo": f"https://github.com/{org}/AudioVideoEngine-CPP/tree/main",
        "local_workspace_root": Path(os.getenv("MUNICIPAL_LOCAL_ROOT", "data/municipal_workspace")),
        "cloud_endpoint": os.getenv("CLOUD_STORAGE_ENDPOINT", "cloud://municipal-vault"),
    }
