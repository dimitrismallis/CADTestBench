import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units: user provided in "units" (no unit system enforced). Treat as mm-equivalent scalar.
        L = 0.0625   # "length" (short in this design)
        W = 0.75     # "width" (elongated edge to be shared)
        H = 0.0034   # "height"/thickness
    
        TOL = 1e-6
    
        # --- Step 1: Floor plate (lies on XY, thickness along Z) ---
        # Make a box with: X=L, Y=W, Z=H, and place it so:
        # - It spans x in [0, L] (so the long shared edge can be at x=0)
        # - It spans y in [-W/2, +W/2] (centered in Y)
        # - It spans z in [0, H] (bottom at z=0)
        floor = (
            cq.Workplane("XY")
            .box(L, W, H, centered=(False, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb1 = floor.val().BoundingBox()
        vol1 = floor.val().Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Floor plate] BoundingBox (xlen,ylen,zlen): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} (expected {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Floor plate] BoundingBox mins/maxs: "
              f"x[{bb1.xmin:.6f},{bb1.xmax:.6f}] y[{bb1.ymin:.6f},{bb1.ymax:.6f}] z[{bb1.zmin:.6f},{bb1.zmax:.6f}] "
              "(expected x[0,L], y[-W/2,W/2], z[0,H])")
        print(f"[Step 1 - Floor plate] Volume: {vol1:.10f} (expected {exp_vol1:.10f})")
        print(f"[Step 1 - Floor plate] Faces: {floor.faces().size()} (expected 6)")
        ok1 = (
            abs(bb1.xlen - L) < 1e-9 and abs(bb1.ylen - W) < 1e-9 and abs(bb1.zlen - H) < 1e-9
            and abs(vol1 - exp_vol1) / exp_vol1 < 1e-9
            and floor.faces().size() == 6
        )
        print(f"[Step 1 - Floor plate] {'PASS' if ok1 else 'MISMATCH: floor dims/volume/faces'}")
    
        # --- Step 2: Wall plate (lies on YZ, thickness along X) ---
        # Build a box with: X=H (thickness), Y=W (long edge), Z=L (height of wall)
        # Place it so:
        # - It spans x in [-H, 0] so its inner face is at x=0 to meet the floor edge.
        # - It spans y in [-W/2, +W/2] to align long edge.
        # - It spans z in [0, L] to sit on the floor (z=0).
        wall = (
            cq.Workplane("XY")
            .box(H, W, L, centered=(False, True, False))
            .translate((-H, 0, 0))  # move from x=[0,H] to x=[-H,0]
        )
    
        # --- Debug: Step 2 ---
        bb2 = wall.val().BoundingBox()
        vol2 = wall.val().Volume()
        exp_vol2 = H * W * L
        print("[Step 2 - Wall plate] BoundingBox (xlen,ylen,zlen): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} (expected {H:.6f}, {W:.6f}, {L:.6f})")
        print(f"[Step 2 - Wall plate] BoundingBox mins/maxs: "
              f"x[{bb2.xmin:.6f},{bb2.xmax:.6f}] y[{bb2.ymin:.6f},{bb2.ymax:.6f}] z[{bb2.zmin:.6f},{bb2.zmax:.6f}] "
              "(expected x[-H,0], y[-W/2,W/2], z[0,L])")
        print(f"[Step 2 - Wall plate] Volume: {vol2:.10f} (expected {exp_vol2:.10f})")
        print(f"[Step 2 - Wall plate] Faces: {wall.faces().size()} (expected 6)")
        ok2 = (
            abs(bb2.xlen - H) < 1e-9 and abs(bb2.ylen - W) < 1e-9 and abs(bb2.zlen - L) < 1e-9
            and abs(vol2 - exp_vol2) / exp_vol2 < 1e-9
            and wall.faces().size() == 6
            and abs(bb2.xmax - 0.0) < 1e-9
        )
        print(f"[Step 2 - Wall plate] {'PASS' if ok2 else 'MISMATCH: wall dims/volume/faces/position'}")
    
        # --- Step 3: Union into L-shaped right-angle assembly ---
        result = floor.union(wall)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        exp_vol3 = exp_vol1 + exp_vol2  # ideally no overlap volume when only sharing an edge
        print("[Step 3 - Union] BoundingBox (xlen,ylen,zlen): "
              f"{bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f} (expected xlen=L+H, ylen=W, zlen=L)")
        print(f"[Step 3 - Union] BoundingBox mins/maxs: "
              f"x[{bb3.xmin:.6f},{bb3.xmax:.6f}] y[{bb3.ymin:.6f},{bb3.ymax:.6f}] z[{bb3.zmin:.6f},{bb3.zmax:.6f}] "
              "(expected x[-H,L], y[-W/2,W/2], z[0,L])")
        print(f"[Step 3 - Union] Volume: {vol3:.10f} (expected approx {exp_vol3:.10f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()} (expected >= 10; depends on merging at shared edge)")
        print(f"[Step 3 - Union] Solids: {result.solids().size()} (expected 1)")
        ok3 = (
            result.solids().size() == 1
            and abs(bb3.ylen - W) < 1e-9
            and abs(bb3.xmin + H) < 1e-9
            and abs(bb3.xmax - L) < 1e-9
            and abs(bb3.zmin - 0.0) < 1e-9
            and abs(bb3.zmax - L) < 1e-9
            and abs(vol3 - exp_vol3) / exp_vol3 < 1e-6
        )
        print(f"[Step 3 - Union] {'PASS' if ok3 else 'MISMATCH: union bbox/volume/solids'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall extents expected:
        # X from -H to +L -> xlen = L + H
        # Y from -W/2 to +W/2 -> ylen = W
        # Z from 0 to L -> zlen = L
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xmin - (-H)) < TOL, f"bbox.xmin: expected {-H}, got {bb.xmin}"
        assert abs(bb.xmax - (L)) < TOL, f"bbox.xmax: expected {L}, got {bb.xmax}"
        assert abs(bb.xlen - (L + H)) < TOL, f"bbox.xlen: expected {L+H}, got {bb.xlen}"
    
        assert abs(bb.ylen - W) < TOL, f"bbox.ylen: expected {W}, got {bb.ylen}"
        assert abs(bb.ymin - (-W/2)) < TOL, f"bbox.ymin: expected {-W/2}, got {bb.ymin}"
        assert abs(bb.ymax - (W/2)) < TOL, f"bbox.ymax: expected {W/2}, got {bb.ymax}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"bbox.zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - L) < TOL, f"bbox.zmax: expected {L}, got {bb.zmax}"
        assert abs(bb.zlen - L) < TOL, f"bbox.zlen: expected {L}, got {bb.zlen}"
    
        expected_volume = (L * W * H) + (H * W * L)
        # Should be essentially exact for boxes meeting only along an edge (no overlap volume).
        rel_err = abs(vol - expected_volume) / expected_volume if expected_volume > 0 else 0.0
        assert rel_err < 1e-6, f"Volume: expected {expected_volume}, got {vol} (rel err {rel_err})"
    
        # Feature sanity: no cylindrical faces expected (only planar box faces)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Ensure the "right angle" nature is present via bbox: there is material for x<0 (wall thickness)
        # and for z< H? (floor thickness is tiny along z) - use inside checks at representative points.
        assert solid.isInside((-H/2, 0, L/2), tolerance=1e-9), (
            "Containment: expected point inside wall plate at x=-H/2,z=L/2"
        )
        assert solid.isInside((L/2, 0, H/2), tolerance=1e-9), (
            "Containment: expected point inside floor plate at x=L/2,z=H/2"
        )
    
        # Ensure there is no unintended overlap volume: point that would be inside overlap if plates overlapped in x>0 and z>0 region
        # Choose x=H/2 (>0, outside wall), z=L/2 (>>H, above floor) should be outside.
        assert not solid.isInside((H/2, 0, L/2), tolerance=1e-9), (
            "Containment: expected point (x=H/2,z=L/2) to be outside (no overlap / no extra solid)"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00002221/gpt_generated.stl')
