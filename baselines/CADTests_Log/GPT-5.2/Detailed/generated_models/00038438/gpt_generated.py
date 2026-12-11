import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided in prompt)
        length = 0.375     # interpret as diagonal along X
        width  = 0.11438   # interpret as diagonal along Y
        height = 0.75
    
        TOL = 1e-6
    
        # --- Step 1: Create 2D rhombus wire/profile on XY ---
        # Rhombus with diagonals d1=length (X), d2=width (Y), centered at origin:
        # vertices: (±d1/2,0), (0,±d2/2)
        pts = [
            ( length/2.0, 0.0),
            ( 0.0,  width/2.0),
            (-length/2.0, 0.0),
            ( 0.0, -width/2.0),
        ]
    
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Profile is planar wire(s); BoundingBox is still meaningful.
        bb1 = profile.val().BoundingBox()
        print("[Step 1 - 2D rhombus profile] BoundingBox (wire): "
              f"xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - 2D rhombus profile] Expected xlen~{length:.6f}, ylen~{width:.6f}, zlen~0")
        print(f"[Step 1 - 2D rhombus profile] Stack size: {profile.size()} (expected: 1 wire on stack)")
        # Faces count at this stage is 0 (wire), but report for visibility:
        print(f"[Step 1 - 2D rhombus profile] Faces selected: {profile.faces().size()} (expected: 0)")
        pass1 = (abs(bb1.xlen - length) < 1e-6 and abs(bb1.ylen - width) < 1e-6)
        print(f"[Step 1 - 2D rhombus profile] {'PASS' if pass1 else 'MISMATCH: profile extents not as expected'}")
    
        # --- Step 2: Extrude to height ---
        result = profile.extrude(height)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_area = (length * width) / 2.0
        expected_vol = expected_area * height
        print("[Step 2 - Extrude] BoundingBox: "
              f"xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected: xlen~{length:.6f}, ylen~{width:.6f}, zlen~{height:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.9f} ; Expected volume: {expected_vol:.9f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6 for a convex prism)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        pass2 = (
            abs(bb2.xlen - length) < 1e-6 and
            abs(bb2.ylen - width) < 1e-6 and
            abs(bb2.zlen - height) < 1e-6
        )
        print(f"[Step 2 - Extrude] {'PASS' if pass2 else 'MISMATCH: extruded solid extents not as expected'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - length) < 1e-6, f"Overall X size: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < 1e-6, f"Overall Y size: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-6, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        # Solid existence / counts
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Volume check (exact for this prism; allow tiny numeric tolerance)
        expected_area = (length * width) / 2.0
        expected_vol = expected_area * height
        got_vol = solid.Volume()
        assert abs(got_vol - expected_vol) <= max(1e-9, expected_vol * 1e-8), (
            f"Volume: expected {expected_vol}, got {got_vol}"
        )
    
        # Centering check: should be centered at origin in X/Y and centered in Z at height/2
        c = solid.Center()
        assert abs(c.x) < 1e-9, f"Center X: expected ~0, got {c.x}"
        assert abs(c.y) < 1e-9, f"Center Y: expected ~0, got {c.y}"
        assert abs(c.z - height/2.0) < 1e-9, f"Center Z: expected {height/2.0}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00038438/gpt_generated.stl')
