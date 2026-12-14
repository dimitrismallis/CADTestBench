import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        width = 0.333333
        height = 0.083333
        length = 0.666667  # 0.75 - height
    
        TOL = 1e-4
    
        # Expected area of L in XY:
        # area = (length*height) + (height*width) - (height*height)  (overlap square)
        expected_area = (length * height) + (height * width) - (height * height)
    
        # --- Step 1: Create 2D L-shaped sketch/profile as a single closed wire ---
        # Outline vertices (counter-clockwise), starting at origin:
        # (0,0) -> (length,0) -> (length,height) -> (height,height) ->
        # (height,width) -> (0,width) -> back to (0,0)
        profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(length, 0)
            .lineTo(length, height)
            .lineTo(height, height)
            .lineTo(height, width)
            .lineTo(0, width)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Inspect the pending wire without consuming it via extrude.
        w = profile.wires().val()
        wbb = w.BoundingBox()
        print("[Step 1 - 2D L wire]")
        print(f"[Step 1] Wire BoundingBox: x={wbb.xlen:.6f}, y={wbb.ylen:.6f}, z={wbb.zlen:.6f}")
        print(f"[Step 1] Expected wire BB: x~{length:.6f}, y~{width:.6f}, z~0.000000")
        print(f"[Step 1] Wire count: {profile.wires().size()} (expected: 1)")
        # Soft check for dimensions
        print(f"[Step 1] PASS/MISMATCH: {'PASS' if (abs(wbb.xlen-length) < 5e-6 and abs(wbb.ylen-width) < 5e-6) else 'MISMATCH'}")
    
        # --- Step 2: Extrude the L-profile to create the 3D bracket ---
        result = profile.extrude(width)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = expected_area * width
        print("\n[Step 2 - Extrude to bracket width]")
        print(f"[Step 2] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2] Expected BB: x~{length:.6f}, y~{width:.6f}, z~{width:.6f}")
        print(f"[Step 2] Volume: {vol2:.12f}")
        print(f"[Step 2] Expected volume (L area * width): {expected_vol2:.12f}")
        print(f"[Step 2] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 2] Faces: {result.faces().size()} (informational)")
        print(f"[Step 2] Planar faces: {result.faces('%Plane').size()} (expected > 6 due to concavity)")
        print(f"[Step 2] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 2] PASS/MISMATCH: {'PASS' if (abs(bb2.xlen-length) < 5e-6 and abs(bb2.ylen-width) < 5e-6 and abs(bb2.zlen-width) < 5e-6) else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - width) < TOL, f"Z thickness (extrusion): expected {width}, got {bb.zlen}"
    
        # Placement: profile starts at origin (0,0) and extrudes from z=0
        assert abs(bb.xmin - 0.0) < TOL, f"xmin: expected ~0, got {bb.xmin}"
        assert abs(bb.ymin - 0.0) < TOL, f"ymin: expected ~0, got {bb.ymin}"
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected ~0, got {bb.zmin}"
    
        # Volume check
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol2) < 1e-6, f"Volume: expected {expected_vol2}, got {actual_vol}"
    
        # Topology sanity checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() >= 8, f"Planar faces: expected >= 8 for concave prism, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00996329/gpt_generated.stl')
