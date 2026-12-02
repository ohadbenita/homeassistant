#!/usr/bin/env python3
from pathlib import Path

import trimesh


stl_files = sorted(Path("hardware").rglob("*.stl"))
if not stl_files:
    raise SystemExit("No STL files found under hardware")

for stl_file in stl_files:
    try:
        mesh = trimesh.load_mesh(stl_file, file_type="stl", process=False)
    except Exception as error:
        raise SystemExit(f"{stl_file}: could not parse STL: {error}") from error

    if mesh.is_empty:
        raise SystemExit(f"{stl_file}: mesh is empty")

    mesh.merge_vertices()
    if not mesh.is_watertight or not mesh.is_winding_consistent or not mesh.is_volume:
        raise SystemExit(f"{stl_file}: mesh is not a closed, consistently wound solid")
    if (mesh.area_faces <= 0).any():
        raise SystemExit(f"{stl_file}: mesh contains a degenerate triangle")

    print(f"{stl_file}: valid ({len(mesh.faces)} triangles)")
