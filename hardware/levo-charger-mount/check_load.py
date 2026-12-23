"""Optional comparative static check. A solid model cannot rate a printed part."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import cadquery as cq
import gmsh
import numpy as np
from cvxopt import cholmod, matrix, spmatrix
from skfem import Basis, ElementTetP1, ElementVector, MeshTet, asm
from skfem.models.elasticity import lame_parameters, linear_elasticity

import mount


def mesh_half(size):
    # The center plane is a symmetry boundary. Exclude decorative lettering.
    if hasattr(mount, "structure"):
        body = mount.structure()
    else:  # Original 37e8aae design
        rail, hook = mount.shelf(), mount.hanger()
        body = mount.plate().union(rail)
        for x in mount.HOOKS:
            body = body.union(hook.translate((x, 0, 0)))
    half = body.intersect(mount.block(0, -150, -1, 150, 200, 118))
    gmsh.initialize([])
    try:
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "half.step")
            cq.exporters.export(half, path)
            gmsh.model.occ.importShapes(path)
            gmsh.model.occ.synchronize()
        assert len(gmsh.model.getEntities(3)) == 1
        for key, value in {
            "General.Verbosity": 2,
            "Mesh.MeshSizeMin": 0.48 * size,
            "Mesh.MeshSizeMax": size,
            "Mesh.MeshSizeFromCurvature": 10,
            "Mesh.MeshSizeExtendFromBoundary": 0,
            "Mesh.Algorithm3D": 10,
            "Mesh.Optimize": 1,
            "General.NumThreads": 3,
        }.items():
            gmsh.option.setNumber(key, value)
        gmsh.model.mesh.generate(3)
        tags, coords, _ = gmsh.model.mesh.getNodes()
        index = np.zeros(max(tags) + 1, dtype=int)
        index[tags] = np.arange(len(tags))
        tetra = index[gmsh.model.mesh.getElementsByType(4)[1]].reshape(-1, 4)
        return MeshTet(coords.reshape(-1, 3).T, tetra.T)
    finally:
        gmsh.finalize()


def compare(mesh):
    # Equal downward forces per node within each contact patch, in N and mm.
    basis = Basis(mesh, ElementVector(ElementTetP1()), intorder=1)
    x, y, z = mesh.p
    seat = getattr(mount, "SEAT", mount.BACK)
    plug_z = mount.hanger().val().BoundingBox().zmax - 26
    patches = [
        (abs(y) < 0.001) & ((x - 80) ** 2 + (z - depth) ** 2 < 25)
        for depth in (seat + 11, seat + 73)
    ]
    crown = np.sqrt(np.maximum(0, 36**2 - (x - 51) ** 2))
    patches.append((abs(x - 51) < 12) & (z >= 12) & (z <= 44) & (abs(y + 129 - crown) < 0.2))
    patches.append(
        (abs(y + 85) < 0.0001) & (abs(x - 51) >= 6) & (abs(x - 51) <= 16) & (abs(z - plug_z) <= 6)
    )
    force = np.zeros(basis.N)
    for patch, load in zip(patches, (2, 2, 0.5, 0.5)):
        assert patch.any()
        force[1::3][patch] -= load / patch.sum()

    # Clamp the rear face around each screw. Only X motion is fixed at symmetry.
    fixed = ((x - 73) ** 2 + np.minimum((y - 23) ** 2, (y + 54) ** 2) < 36) & (z < 1e-5)
    free = np.repeat(~fixed, 3)
    free[0::3] &= abs(x) > 1e-6
    lam, mu = lame_parameters(1500.0, 0.35)
    stiffness = asm(linear_elasticity(lam, mu), basis).tocsc()
    k = stiffness[free, :][:, free].tocoo()
    rhs = matrix(force[free])
    cholmod.linsolve(spmatrix(k.data, k.row, k.col, size=k.shape), rhs)
    u = np.zeros_like(force)
    u[free] = np.asarray(rhs).ravel()
    gradient = basis.interpolate(u).grad[:, :, :, 0]
    strain = (gradient + gradient.transpose(1, 0, 2)) / 2
    deviator = 2 * mu * (strain - np.eye(3)[:, :, None] * np.trace(strain, axis1=0, axis2=1) / 3)
    vm = np.sqrt(1.5 * (deviator**2).sum(axis=(0, 1)))
    assert np.isfinite(vm).all()
    print("Tetrahedra", mesh.nelements)
    print(
        "Mean downward motion (mm), rear foot / front foot / coil / plug",
        [-float(u[1::3][patch].mean()) for patch in patches],
    )
    print("Peak von Mises stress (MPa)", vm.max())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=float, default=2.0, choices=(2.0, 2.5))
    compare(mesh_half(parser.parse_args().size))
