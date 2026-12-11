import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 200.0   # "large" length in X
        W = 120.0   # "large" width in Y
        H = 2.0     # "marginal" extrusion height in Z (thin plate)
        TOL = 1e-3
    
        # --- Step 1: Create a large rectangle profile on XY ---
        wp = cq.Workplane("XY").rect(L, W)
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Rectangle profile] Workplane stack size:", wp.size())
        print("[Step 1 - Rectangle profile] Faces on stack (expected: 0, it's a pending wire):", wp.faces().size())
        print("[Step 1 - Rectangle profile] Edges selected (expected: 0 on stack selection; edges not yet a solid):", wp.edges().size())
        print("[Step 1 - Rectangle profile] PASS" if wp.size() >= 1 else "MISMATCH: expected at least one pending wire on stack")
    
        # --- Step 2: Extrude marginally to make a thin plate ---
        result = wp.extrude(H)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected BB: x={L:.3f}, y={W:.3f}, z={H:.3f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.3f} | Expected: {expected_vol:.3f}")
        print(f"[Step 2 - Extrude] Faces (total): {face_count} | Expected: 6 for a rectangular prism")
        print(f"[Step 2 - Extrude] Planar faces: {plane_faces} | Expected: 6")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} | Expected: 0")
        ok_dims = (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL)
        ok_vol = abs(vol - expected_vol) / expected_vol < 1e-6
        ok_faces = (face_count == 6 and plane_faces == 6 and cyl_faces == 0)
        print("[Step 2 - Extrude] PASS" if (ok_dims and ok_vol and ok_faces) else "MISMATCH: extruded plate does not match expectations")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
        assert abs(vol - (L * W * H)) / (L * W * H) < 1e-6, f"Volume: expected {L*W*H}, got {vol}"
    
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Symmetry/centering check: should be centered at origin in X/Y, and from z=0..H for extrude from XY
        # CadQuery extrude from the sketch face on XY puts the solid typically from z=0 to z=H.
        assert abs(bb.xmin + L/2) < TOL and abs(bb.xmax - L/2) < TOL, f"X extents: expected [-{L/2}, {L/2}], got [{bb.xmin}, {bb.xmax}]"
        assert abs(bb.ymin + W/2) < TOL and abs(bb.ymax - W/2) < TOL, f"Y extents: expected [-{W/2}, {W/2}], got [{bb.ymin}, {bb.ymax}]"
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - H) < TOL, f"Z extents: expected [0, {H}], got [{bb.zmin}, {bb.zmax}]"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00006013/gpt_generated.stl')
