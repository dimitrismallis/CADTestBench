import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        width   = 0.333333   # extrusion depth
        height  = 0.083333   # thickness of each leg
        length  = 0.666667   # horizontal leg length (0.75 - height)
        total_h = 0.75       # total vertical height of the L (length + height)
    
        # The L-shape profile (in XY plane):
        #   - Horizontal leg: from x=0 to x=(length+height), y=0 to y=height
        #   - Vertical leg:   from x=0 to x=height,          y=0 to y=total_h
        # Combined: an L with the corner at bottom-left
    
        # --- Step 1: Build the L-shaped 2D profile using a closed wire ---
        # Points of the L (counter-clockwise):
        # (0,0) -> (length+height, 0) -> (length+height, height) -> (height, height) -> (height, total_h) -> (0, total_h) -> (0,0)
        full_w = length + height  # = 0.666667 + 0.083333 = 0.75
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(full_w, 0)
            .lineTo(full_w, height)
            .lineTo(height, height)
            .lineTo(height, total_h)
            .lineTo(0, total_h)
            .close()
            .extrude(width)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = (full_w * height + height * (total_h - height)) * width
        # = (0.75 * 0.083333 + 0.083333 * 0.666667) * 0.333333
        face_count = result.faces().size()
        print(f"[Step 1 - L-bracket extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - L-bracket extrude] Expected BB: x={full_w:.6f}, y={total_h:.6f}, z={width:.6f}")
        print(f"[Step 1 - L-bracket extrude] Volume: {vol:.6f}")
        print(f"[Step 1 - L-bracket extrude] Expected Volume: {expected_vol:.6f}")
        print(f"[Step 1 - L-bracket extrude] Face count: {face_count} (expected: 8 for L-shape)")
        print(f"[Step 1 - L-bracket extrude] BB x {'PASS' if abs(bb.xlen - full_w) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - L-bracket extrude] BB y {'PASS' if abs(bb.ylen - total_h) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - L-bracket extrude] BB z {'PASS' if abs(bb.zlen - width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - L-bracket extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.0001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - full_w) < TOL, f"BB xlen: expected {full_w:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - total_h) < TOL, f"BB ylen: expected {total_h:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - width) < TOL, f"BB zlen: expected {width:.6f}, got {bb.zlen:.6f}"
    
        # Volume check: L area * extrusion depth
        # L area = full_w * height + height * (total_h - height)
        #        = 0.75 * 0.083333 + 0.083333 * 0.666667
        l_area = full_w * height + height * (total_h - height)
        expected_vol = l_area * width
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: L-shape extrusion has 8 faces
        # (2 L-shaped end faces + 6 rectangular side faces for 6 edges of the L)
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # The bracket should have no cylindrical faces (no holes)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Check that the shape is a single solid
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        # Check key dimensions match spec
        assert abs(width - 0.333333) < TOL, f"Width param mismatch"
        assert abs(height - 0.083333) < TOL, f"Height param mismatch"
        assert abs(length - 0.666667) < TOL, f"Length param mismatch"
    
        # Verify the L-shape by checking that the center of the bounding box
        # is NOT the center of mass (since L is asymmetric)
        com = cq.Shape.centerOfMass(result.val())
        bb_cx = (bb.xmin + bb.xmax) / 2
        bb_cy = (bb.ymin + bb.ymax) / 2
        print(f"[Verification] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Verification] BBox center: ({bb_cx:.4f}, {bb_cy:.4f})")
        # CoM should be offset from bbox center (L is not symmetric)
        assert abs(com.x - bb_cx) > 0.01 or abs(com.y - bb_cy) > 0.01, \
            "L-shape should have CoM offset from bounding box center"
    
        print("[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00996329/gpt_generated.stl')
