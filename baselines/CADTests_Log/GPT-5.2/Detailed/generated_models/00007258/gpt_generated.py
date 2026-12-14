import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by user)
        L = 0.19091  # length along X
        W = 0.01705  # width along Y
        H = 0.75     # height along Z
    
        TOL = 1e-6
    
        # --- Step 1: Centered rectangular prism (box) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        face_count = result.faces().size()
        center = solid.Center()
    
        print("[Step 1 - Box] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.8f}, {bb.ylen:.8f}, {bb.zlen:.8f}) "
              f"Expected: ({L:.8f}, {W:.8f}, {H:.8f})")
        print(f"[Step 1 - Box] Volume: {vol:.12f} Expected: {expected_vol:.12f}")
        print(f"[Step 1 - Box] Faces: {face_count} Expected: 6")
        print(f"[Step 1 - Box] Center: ({center.x:.8f}, {center.y:.8f}, {center.z:.8f}) Expected: (0, 0, 0)")
        dims_ok = (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL)
        vol_ok = abs(vol - expected_vol) < max(TOL, expected_vol * 1e-9)
        faces_ok = (face_count == 6)
        center_ok = (abs(center.x) < TOL and abs(center.y) < TOL and abs(center.z) < TOL)
        print(f"[Step 1 - Box] {'PASS' if (dims_ok and vol_ok and faces_ok and center_ok) else 'MISMATCH: check dimensions/volume/faces/center'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        center = final_solid.Center()
        vol = final_solid.Volume()
    
        assert abs(bb.xlen - L) < 1e-6, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-6, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 1e-6, f"Z height: expected {H}, got {bb.zlen}"
    
        assert abs(center.x - 0.0) < 1e-6, f"Center X: expected 0, got {center.x}"
        assert abs(center.y - 0.0) < 1e-6, f"Center Y: expected 0, got {center.y}"
        assert abs(center.z - 0.0) < 1e-6, f"Center Z: expected 0, got {center.z}"
    
        expected_vol = L * W * H
        assert abs(vol - expected_vol) < max(1e-6, expected_vol * 1e-9), f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Symmetry check via bounding box extents around origin
        assert abs(bb.xmin + bb.xmax) < 1e-6, f"X symmetry: expected xmin=-xmax, got xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < 1e-6, f"Y symmetry: expected ymin=-ymax, got ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmin + bb.zmax) < 1e-6, f"Z symmetry: expected zmin=-zmax, got zmin={bb.zmin}, zmax={bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00007258/gpt_generated.stl')
