import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        main_x = 1.1056
        main_y = 1.22951
    
        tab_x = 1.76342
        tab_y = 0.368852
        tab_height_note = 2 * tab_y  # informational from prompt
        depth = 0.122951
    
        TOL = 1e-4
    
        # Tab centers so inner edges sit on main rectangle's left/right edges
        x_offset = (main_x / 2.0) + (tab_x / 2.0)
        tab_pts = [(+x_offset, 0.0), (-x_offset, 0.0)]
    
        def build_profile() -> cq.Workplane:
            # Single closed outline as union of rectangles; extrude will fuse them
            return (
                cq.Workplane("XY")
                .rect(main_x, main_y)
                .pushPoints(tab_pts)
                .rect(tab_x, tab_y)
            )
    
        # --- Step 1: Main rectangle sanity via separate thin solid ---
        tmp1 = cq.Workplane("XY").rect(main_x, main_y).extrude(0.001)
        bb1 = tmp1.val().BoundingBox()
        print(f"[Step 1 - Main rectangle] Expected XY: {main_x} x {main_y}")
        print(f"[Step 1 - Main rectangle] BoundingBox (tmp): x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Main rectangle] Volume (tmp): {tmp1.val().Volume():.9f} (expected ~{main_x*main_y*0.001:.9f})")
        print(f"[Step 1 - Main rectangle] PASS/MISMATCH: "
              f"{'PASS' if abs(bb1.xlen-main_x)<TOL and abs(bb1.ylen-main_y)<TOL else 'MISMATCH'}")
    
        # --- Step 2: Build the profile (do not consume it yet) ---
        profile = build_profile()
    
        # --- Debug: Step 2 ---
        # Use a *separately built* profile for debug extrusion to avoid consuming pending wires
        tmp2 = build_profile().extrude(0.001)
        bb2 = tmp2.val().BoundingBox()
        expected_x = main_x + 2.0 * tab_x
        expected_y = max(main_y, tab_y)
        print(f"[Step 2 - Add tabs] Tab size XY: {tab_x} x {tab_y} (note 2D height note={tab_height_note})")
        print(f"[Step 2 - Add tabs] Expected overall XY bounds: x={expected_x:.6f}, y={expected_y:.6f}")
        print(f"[Step 2 - Add tabs] BoundingBox (tmp): x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Add tabs] Faces (tmp): {tmp2.faces().size()} (non-6 is OK: stepped outline)")
        print(f"[Step 2 - Add tabs] PASS/MISMATCH: "
              f"{'PASS' if abs(bb2.xlen-expected_x)<TOL and abs(bb2.ylen-expected_y)<TOL else 'MISMATCH'}")
    
        # --- Step 3: Final extrusion ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_area = (main_x * main_y) + 2.0 * (tab_x * tab_y)
        expected_vol = expected_area * depth
        print(f"[Step 3 - Extrude] Expected depth: {depth:.6f}")
        print(f"[Step 3 - Extrude] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Extrude] Expected BB: x={expected_x:.6f}, y={expected_y:.6f}, z={depth:.6f}")
        print(f"[Step 3 - Extrude] Volume: {vol3:.9f}, expected: {expected_vol:.9f}")
        print(f"[Step 3 - Extrude] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 3 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 3 - Extrude] PASS/MISMATCH: "
              f"{'PASS' if abs(bb3.zlen-depth)<TOL and result.solids().size()==1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z: expected {depth}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        c = result.val().Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center XY: expected near (0,0), got ({c.x},{c.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997065/gpt_generated.stl')
