import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (convert meters -> millimeters) ---
        L_m = 0.61135
        W_m = 0.36026
        H_m = 0.33843
    
        L = L_m * 1000.0
        W = W_m * 1000.0
        H = H_m * 1000.0
    
        print(f"[Params] Target size (mm): L={L:.5f}, W={W:.5f}, H={H:.5f}")
    
        # --- Step 1: Create centered rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        face_cnt = result.faces().size()
        plane_face_cnt = result.faces("%Plane").size()
        center = solid.Center()
    
        print(f"[Step 1 - Box] BoundingBox (mm): xlen={bb.xlen:.5f}, ylen={bb.ylen:.5f}, zlen={bb.zlen:.5f}")
        print(f"[Step 1 - Box] Expected (mm):     xlen={L:.5f}, ylen={W:.5f}, zlen={H:.5f}")
        print(f"[Step 1 - Box] BoundingBox mins/maxs: "
              f"x=({bb.xmin:.5f},{bb.xmax:.5f}) y=({bb.ymin:.5f},{bb.ymax:.5f}) z=({bb.zmin:.5f},{bb.zmax:.5f})")
        print(f"[Step 1 - Box] Center (mm): x={center.x:.6f}, y={center.y:.6f}, z={center.z:.6f} (expected ~0,0,0)")
        print(f"[Step 1 - Box] Volume (mm^3): {vol:.3f}")
        print(f"[Step 1 - Box] Expected volume (mm^3): {expected_vol:.3f}")
        print(f"[Step 1 - Box] Faces: {face_cnt} (expected: 6)")
        print(f"[Step 1 - Box] Planar faces: {plane_face_cnt} (expected: 6)")
        dims_ok = (abs(bb.xlen - L) < 1e-6) and (abs(bb.ylen - W) < 1e-6) and (abs(bb.zlen - H) < 1e-6)
        center_ok = (abs(center.x) < 1e-6) and (abs(center.y) < 1e-6) and (abs(center.z) < 1e-6)
        faces_ok = (face_cnt == 6) and (plane_face_cnt == 6)
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-9
        print(f"[Step 1 - Box] {'PASS' if (dims_ok and center_ok and faces_ok and vol_ok) else 'MISMATCH: box properties not as expected'}")
    
        # --- Final object verification ---
        TOL = 1e-6  # mm for dimensions/centering
    
        solid = result.val()
        bb = solid.BoundingBox()
        center = solid.Center()
        vol = solid.Volume()
    
        # Dimensions
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H} mm, got {bb.zlen} mm"
    
        # Centering at origin (by bounding box symmetry and center)
        assert abs(bb.xmin + bb.xmax) < TOL, f"X centered: expected xmin=-xmax, got xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < TOL, f"Y centered: expected ymin=-ymax, got ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmin + bb.zmax) < TOL, f"Z centered: expected zmin=-zmax, got zmin={bb.zmin}, zmax={bb.zmax}"
        assert abs(center.x) < TOL and abs(center.y) < TOL and abs(center.z) < TOL, (
            f"Solid center: expected (0,0,0), got ({center.x},{center.y},{center.z})"
        )
    
        # Topology
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume
        expected_vol = L * W * H
        assert abs(vol - expected_vol) / expected_vol < 1e-9, f"Volume: expected {expected_vol} mm^3, got {vol} mm^3"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00031181/gpt_generated.stl')
