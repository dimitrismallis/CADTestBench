import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_w = 40.0   # overall width in X
        outer_h = 30.0   # overall height in Y
        wall = 5.0       # wall thickness (side walls and bottom)
        depth = 4.0      # extrusion thickness in Z ("small amount")
    
        inner_w = outer_w - 2 * wall
        inner_h = outer_h - wall       # leaves bottom wall thickness = wall
        inner_center_y = wall / 2.0    # positions inner so its top coincides with outer top
    
        TOL = 1e-2
    
        # --- Step 1: Create the outer and inner sketches (2D) ---
        outer_sk = cq.Sketch().rect(outer_w, outer_h)
        inner_sk = cq.Sketch().rect(inner_w, inner_h).moved(cq.Location(cq.Vector(0, inner_center_y, 0)))
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Sketches] outer_sk type:", type(outer_sk))
        print("[Step 1 - Sketches] inner_sk type:", type(inner_sk))
        print("[Step 1 - Sketches] Params:",
              f"outer=({outer_w}x{outer_h}), inner=({inner_w}x{inner_h}) @ y={inner_center_y}")
        print("[Step 1 - Sketches] PASS/MISMATCH:",
              "PASS" if inner_w > 0 and inner_h > 0 and wall > 0 else "MISMATCH: invalid dimensions")
    
        # --- Step 2: Boolean subtract to create U-shaped sketch face ---
        u_sk = outer_sk.face(inner_sk, mode="s")
    
        # --- Debug: Step 2 ---
        print("[Step 2 - U sketch] u_sk type:", type(u_sk))
    
        # Robust debug: do a tiny temporary extrude to confirm the face exists and has the right area.
        probe_thk = 1.0
        probe = cq.Workplane("XY").placeSketch(u_sk).extrude(probe_thk)
    
        bb2 = probe.val().BoundingBox()
        vol2 = probe.val().Volume()
        expected_area = outer_w * outer_h - inner_w * inner_h
        expected_probe_vol = expected_area * probe_thk
    
        print(f"[Step 2 - U sketch probe] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} "
              f"(expected: {outer_w:.2f}, {outer_h:.2f}, {probe_thk:.2f})")
        print(f"[Step 2 - U sketch probe] Volume: {vol2:.2f} (expected: {expected_probe_vol:.2f})")
        print(f"[Step 2 - U sketch probe] Solids: {probe.solids().size()} (expected: 1)")
        print("[Step 2 - U sketch probe] PASS/MISMATCH:",
              "PASS" if abs(bb2.xlen - outer_w) < TOL and abs(bb2.ylen - outer_h) < TOL
                      and abs(bb2.zlen - probe_thk) < TOL
                      and abs(vol2 - expected_probe_vol) / expected_probe_vol < 0.02
              else "MISMATCH: probe indicates sketch/area issue")
    
        # --- Step 3: Extrude the U-shaped face by a small amount ---
        result = cq.Workplane("XY").placeSketch(u_sk).extrude(depth)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_area * depth
        print(f"[Step 3 - Extrude] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f} "
              f"(expected: {outer_w:.2f}, {outer_h:.2f}, {depth:.2f})")
        print(f"[Step 3 - Extrude] Volume: {vol3:.2f} (expected: {expected_vol3:.2f})")
        print(f"[Step 3 - Extrude] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 3 - Extrude] Faces: {result.faces().size()} (informational)")
        print(f"[Step 3 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print("[Step 3 - Extrude] PASS/MISMATCH:",
              "PASS" if abs(bb3.xlen - outer_w) < TOL and abs(bb3.ylen - outer_h) < TOL and abs(bb3.zlen - depth) < TOL
              else "MISMATCH: overall dimensions")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z: expected {depth}, got {bb.zlen}"
    
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        assert abs(vol - expected_vol3) / expected_vol3 < 0.02, (
            f"Volume: expected ~{expected_vol3:.2f}, got {vol:.2f}"
        )
    
        # Containment sanity checks:
        solid = result.val()
        assert not solid.isInside((0, outer_h / 2 - wall / 2, depth / 2)), (
            "Void check: expected top-center point to be outside the solid"
        )
        assert solid.isInside((0, -outer_h / 2 + wall / 2, depth / 2)), (
            "Material check: expected bottom-center point to be inside the solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672098/gpt_generated.stl')
