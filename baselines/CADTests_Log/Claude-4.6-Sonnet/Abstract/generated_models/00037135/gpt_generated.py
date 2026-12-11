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
        # 'h' shape dimensions
        leg_w = 10       # width of each leg
        total_h = 60     # total height of the 'h'
        total_w = 60     # total width of the 'h'
        cross_y_bot = 30 # crossbar bottom y
        cross_y_top = 40 # crossbar top y
        depth = 20       # extrusion depth along Z
    
        # The 'h' shape is composed of three rectangles:
        # 1. Left leg:   x=[0,10],  y=[0,60]
        # 2. Crossbar:   x=[0,60],  y=[30,40]
        # 3. Right leg:  x=[50,60], y=[0,40]
        # Union of these three = 'h' profile
    
        # --- Step 1: Build the left leg rectangle ---
        # Using Sketch API to build the 'h' profile
        # We'll use the Workplane fluent API with boolean unions
    
        # Left leg: centered at (5, 30), size 10 x 60
        left_leg = (
            cq.Workplane("XY")
            .center(5, 30)
            .rect(leg_w, total_h)
            .extrude(depth)
        )
    
        # --- Debug: Step 1 ---
        bb1 = left_leg.val().BoundingBox()
        print(f"[Step 1 - Left Leg] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Left Leg] Expected: 10 x 60 x 20")
        vol1 = left_leg.val().Volume()
        print(f"[Step 1 - Left Leg] Volume: {vol1:.2f} (expected: {leg_w * total_h * depth:.2f})")
        print(f"[Step 1 - Left Leg] {'PASS' if abs(bb1.xlen - leg_w) < 0.01 and abs(bb1.ylen - total_h) < 0.01 and abs(bb1.zlen - depth) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Build the crossbar rectangle ---
        # Crossbar: x=[0,60], y=[30,40] => centered at (30, 35), size 60 x 10
        cross_cx = total_w / 2       # 30
        cross_cy = (cross_y_bot + cross_y_top) / 2  # 35
        cross_h_size = cross_y_top - cross_y_bot     # 10
    
        crossbar = (
            cq.Workplane("XY")
            .center(cross_cx, cross_cy)
            .rect(total_w, cross_h_size)
            .extrude(depth)
        )
    
        # --- Debug: Step 2 ---
        bb2 = crossbar.val().BoundingBox()
        print(f"[Step 2 - Crossbar] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Crossbar] Expected: 60 x 10 x 20")
        vol2 = crossbar.val().Volume()
        print(f"[Step 2 - Crossbar] Volume: {vol2:.2f} (expected: {total_w * cross_h_size * depth:.2f})")
        print(f"[Step 2 - Crossbar] {'PASS' if abs(bb2.xlen - total_w) < 0.01 and abs(bb2.ylen - cross_h_size) < 0.01 and abs(bb2.zlen - depth) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Build the right leg rectangle ---
        # Right leg: x=[50,60], y=[0,40] => centered at (55, 20), size 10 x 40
        right_leg_h = cross_y_top   # 40
        right_cx = total_w - leg_w / 2  # 55
        right_cy = right_leg_h / 2      # 20
    
        right_leg = (
            cq.Workplane("XY")
            .center(right_cx, right_cy)
            .rect(leg_w, right_leg_h)
            .extrude(depth)
        )
    
        # --- Debug: Step 3 ---
        bb3 = right_leg.val().BoundingBox()
        print(f"[Step 3 - Right Leg] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Right Leg] Expected: 10 x 40 x 20")
        vol3 = right_leg.val().Volume()
        print(f"[Step 3 - Right Leg] Volume: {vol3:.2f} (expected: {leg_w * right_leg_h * depth:.2f})")
        print(f"[Step 3 - Right Leg] {'PASS' if abs(bb3.xlen - leg_w) < 0.01 and abs(bb3.ylen - right_leg_h) < 0.01 and abs(bb3.zlen - depth) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 4: Union all three parts to form the 'h' profile extruded ---
        result = left_leg.union(crossbar).union(right_leg)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        print(f"[Step 4 - Union 'h'] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union 'h'] Expected overall: 60 x 60 x 20")
        vol4 = result.val().Volume()
        # Volume = left_leg + crossbar + right_leg - overlaps
        # Overlap between left_leg and crossbar: x=[0,10], y=[30,40] => 10*10*20 = 2000
        # Overlap between right_leg and crossbar: x=[50,60], y=[30,40] => 10*10*20 = 2000
        # No overlap between left_leg and right_leg
        overlap_left_cross = leg_w * cross_h_size * depth   # 2000
        overlap_right_cross = leg_w * cross_h_size * depth  # 2000
        expected_vol = (leg_w * total_h * depth) + (total_w * cross_h_size * depth) + (leg_w * right_leg_h * depth) - overlap_left_cross - overlap_right_cross
        print(f"[Step 4 - Union 'h'] Volume: {vol4:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 4 - Union 'h'] {'PASS' if abs(bb4.xlen - total_w) < 0.01 and abs(bb4.ylen - total_h) < 0.01 and abs(bb4.zlen - depth) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 4 - Union 'h'] Volume check: {'PASS' if abs(vol4 - expected_vol) < 1.0 else f'MISMATCH: got {vol4:.2f}, expected {expected_vol:.2f}'}")
        print(f"[Step 4 - Union 'h'] Faces: {result.faces().size()}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - total_w) < TOL, f"Overall X: expected {total_w}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - total_h) < TOL, f"Overall Y: expected {total_h}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z: expected {depth}, got {bb.zlen:.4f}"
    
        # Bounding box position
        assert abs(bb.xmin - 0) < TOL, f"xmin: expected 0, got {bb.xmin:.4f}"
        assert abs(bb.ymin - 0) < TOL, f"ymin: expected 0, got {bb.ymin:.4f}"
        assert abs(bb.zmin - 0) < TOL, f"zmin: expected 0, got {bb.zmin:.4f}"
        assert abs(bb.xmax - total_w) < TOL, f"xmax: expected {total_w}, got {bb.xmax:.4f}"
        assert abs(bb.ymax - total_h) < TOL, f"ymax: expected {total_h}, got {bb.ymax:.4f}"
        assert abs(bb.zmax - depth) < TOL, f"zmax: expected {depth}, got {bb.zmax:.4f}"
    
        # Volume check
        vol = result.val().Volume()
        assert abs(vol - expected_vol) < 1.0, f"Volume: expected {expected_vol:.2f}, got {vol:.2f}"
    
        # The 'h' shape should have exactly 1 solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # The shape should be a valid 'h' - check that the upper-right region is empty
        # Point in upper-right gap (x=30, y=50) should NOT be inside the solid
        test_point_gap = (30, 50, 10)  # inside the gap of 'h' (upper right)
        solid_shape = result.val()
        assert not solid_shape.isInside(test_point_gap), \
            f"Point {test_point_gap} should be OUTSIDE the 'h' shape (gap region)"
    
        # Point in left leg should be inside
        test_point_left = (5, 50, 10)  # inside left leg upper part
        assert solid_shape.isInside(test_point_left), \
            f"Point {test_point_left} should be INSIDE the 'h' shape (left leg)"
    
        # Point in crossbar should be inside
        test_point_cross = (30, 35, 10)  # inside crossbar
        assert solid_shape.isInside(test_point_cross), \
            f"Point {test_point_cross} should be INSIDE the 'h' shape (crossbar)"
    
        # Point in right leg should be inside
        test_point_right = (55, 20, 10)  # inside right leg
        assert solid_shape.isInside(test_point_right), \
            f"Point {test_point_right} should be INSIDE the 'h' shape (right leg)"
    
        # Point completely outside should not be inside
        test_point_outside = (30, 50, 25)  # above the solid (z > depth)
        assert not solid_shape.isInside(test_point_outside), \
            f"Point {test_point_outside} should be OUTSIDE the 'h' shape"
    
        print("\n[Final Verification] All assertions PASSED!")
        print(f"[Final Verification] Bench 'h' shape: {total_w}mm wide x {total_h}mm tall x {depth}mm deep")
        print(f"[Final Verification] Volume: {vol:.2f} mm³")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00037135/gpt_generated.stl')
