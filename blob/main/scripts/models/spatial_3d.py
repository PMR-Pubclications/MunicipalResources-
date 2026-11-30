import math
from typing import Dict, Any

def compute_xyz_perspective(
    x: float,
    y: float,
    z: float,
    fov_deg: float = 60.0,
    camera_pos: tuple = (0.0, 0.0, -5.0),
) -> Dict[str, float]:
    cx, cy, cz = camera_pos
    dx, dy, dz = x - cx, y - cy, z - cz
    distance = math.sqrt(dx * dx + dy * dy + dz * dz)
    safe_depth = max(abs(dz), 1e-6)
    fov_rad = math.radians(max(1.0, min(179.0, fov_deg)))
    scale = 1.0 / math.tan(fov_rad / 2.0)

    return {
        "x": x,
        "y": y,
        "z": z,
        "euclidean_distance_m": round(distance, 6),
        "projected_u": round((dx * scale) / safe_depth, 6),
        "projected_v": round((dy * scale) / safe_depth, 6),
        "perspective_scale": round(scale / safe_depth, 6),
    }

def render_spatial_artifact(
    prompt: str,
    x: float,
    y: float,
    z: float,
    fov_deg: float,
    export_format: str,
    author_user: str,
) -> Dict[str, Any]:
    fmt = export_format.upper()
    if fmt not in {"STL", "PNG", "JPEG"}:
        raise ValueError(f"Unsupported 3D/image export format: {export_format}")

    metrics = compute_xyz_perspective(x=x, y=y, z=z, fov_deg=fov_deg)

    if fmt == "STL":
        # Binary/ASCII triangle mesh stub anchored at (x, y, z)
        content = (
            f"solid annon_spatial_object\n"
            f"  facet normal 0.000000 0.000000 1.000000\n"
            f"    outer loop\n"
            f"      vertex {x:.4f} {y:.4f} {z:.4f}\n"
            f"      vertex {x + 1.0:.4f} {y:.4f} {z:.4f}\n"
            f"      vertex {x:.4f} {y + 1.0:.4f} {z:.4f}\n"
            f"    endloop\n"
            f"  endfacet\n"
            f"endsolid annon_spatial_object\n"
        ).encode("utf-8")
        ext = "stl"
    elif fmt == "PNG":
        content = f"PNG_RENDER|AUTHOR={author_user}|PROMPT={prompt}|METRICS={metrics}".encode("utf-8")
        ext = "png"
    else:
        content = f"JPEG_RENDER|AUTHOR={author_user}|PROMPT={prompt}|METRICS={metrics}".encode("utf-8")
        ext = "jpg"

    return {
        "extension": ext,
        "bytes": content,
        "spatial_metrics": metrics,
    }
