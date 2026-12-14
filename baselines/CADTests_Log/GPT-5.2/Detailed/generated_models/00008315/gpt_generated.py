import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 0.75     # length (X)
        W = 0.0075   # width  (Y)
        H = 0.075    # height (Z)
    
        # --- Step 1: Create centered rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces = result.faces().size()
        expected_vol = L * W * H
    
        print("[Step 1 - Box] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"[Step 1 - Box] Expected (L, W, H): ({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Box] Volume: {vol:.9f} | Expected: {expected_vol:.9f}")
        print(f"[Step 1 - Box] Face count: {faces} | Expected: 6")
        center = solid.Center()
        print(f"[Step 1 - Box] Center: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f}) | Expected: (0,0,0)")
    
        ok_dims = (abs(bb.xlen - L) < 1e-6) and (abs(bb.ylen - W) < 1e-6) and (abs(bb.zlen - H) < 1e-6)
        ok_faces = (faces == 6)
        ok_center = (abs(center.x) < 1e-9) and (abs(center.y) < 1e-9) and (abs(center.z) < 1e-9)
        ok_vol = abs(vol - expected_vol) < 1e-9
    
        print(f"[Step 1 - Box] {'PASS' if (ok_dims and ok_faces and ok_center and ok_vol) else 'MISMATCH: check dimensions/volume/center/faces'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        VTOL = 1e-9
        CTOL = 1e-9
    
        solid = result.val()
        bb = solid.BoundingBox()
        center = solid.Center()
        vol = solid.Volume()
    
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        assert abs(center.x) < CTOL and abs(center.y) < CTOL and abs(center.z) < CTOL, (
            f"Center: expected (0,0,0), got ({center.x},{center.y},{center.z})"
        )
    
        assert abs(vol - (L * W * H)) < VTOL, f"Volume: expected {L*W*H}, got {vol}"
    
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces('%Plane').size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces('%Cylinder').size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Symmetry check via bounding box extents about origin
        assert abs(bb.xmin + bb.xmax) < TOL, f"X symmetry: expected xmin=-xmax, got xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < TOL, f"Y symmetry: expected ymin=-ymax, got ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmin + bb.zmax) < TOL, f"Z symmetry: expected zmin=-zmax, got zmin={bb.zmin}, zmax={bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00008315/gpt_generated.stl')
