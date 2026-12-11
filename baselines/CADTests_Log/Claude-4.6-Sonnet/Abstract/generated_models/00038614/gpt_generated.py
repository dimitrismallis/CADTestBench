import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_size   = 100.0   # outer square side length (mm)
        frame_height = 10.0    # height / thickness of the frame (mm)
        wall_thick   = 10.0    # wall thickness on each side (mm)
        inner_size   = outer_size - 2 * wall_thick  # = 80.0 mm
    
        # ----------------------------------------------------------------
        # Step 1: Create the outer square box (100 x 100 x 10)
        # ----------------------------------------------------------------
        outer = cq.Workplane("XY").box(outer_size, outer_size, frame_height)
    
        # --- Debug: Step 1 ---
        bb1 = outer.val().BoundingBox()
        vol1 = outer.val().Volume()
        expected_vol1 = outer_size * outer_size * frame_height
        print(f"[Step 1 - Outer box] BBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Outer box] Expected: {outer_size} x {outer_size} x {frame_height}")
        print(f"[Step 1 - Outer box] Volume: {vol1:.4f}  Expected: {expected_vol1:.4f}")
        print(f"[Step 1 - Outer box] Faces: {outer.faces().size()} (expected 6 for a plain box)")
        print(f"[Step 1 - Outer box] {'PASS' if abs(bb1.xlen - outer_size) < 0.01 and abs(bb1.ylen - outer_size) < 0.01 and abs(bb1.zlen - frame_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # ----------------------------------------------------------------
        # Step 2: Create the inner square cutout (80 x 80 x 10) and subtract
        # ----------------------------------------------------------------
        inner_cut = cq.Workplane("XY").box(inner_size, inner_size, frame_height)
        frame = outer.cut(inner_cut)
    
        # --- Debug: Step 2 ---
        bb2 = frame.val().BoundingBox()
        vol2 = frame.val().Volume()
        expected_vol2 = (outer_size**2 - inner_size**2) * frame_height
        print(f"\n[Step 2 - Frame (after cut)] BBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Frame (after cut)] Expected BBox: {outer_size} x {outer_size} x {frame_height}")
        print(f"[Step 2 - Frame (after cut)] Volume: {vol2:.4f}  Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Frame (after cut)] Faces: {frame.faces().size()} (expected 10: 2 outer top/bot + 4 outer sides + 4 inner sides)")
        print(f"[Step 2 - Frame (after cut)] Planar faces: {frame.faces('%Plane').size()} (expected 10)")
        print(f"[Step 2 - Frame (after cut)] BBox PASS: {'PASS' if abs(bb2.xlen - outer_size) < 0.01 and abs(bb2.ylen - outer_size) < 0.01 and abs(bb2.zlen - frame_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Frame (after cut)] Volume PASS: {'PASS' if abs(vol2 - expected_vol2) < 0.1 else 'MISMATCH'}")
    
        # ----------------------------------------------------------------
        # Step 3: Verify wall thickness via bounding box of inner opening
        # ----------------------------------------------------------------
        # The inner opening should be 80x80 centered at origin
        # Check that a point inside the opening is NOT inside the solid
        inner_point = (0.0, 0.0, 0.0)   # center of the frame — should be empty
        outer_point = (45.0, 0.0, 0.0)  # inside the wall material — should be solid
    
        solid_shape = frame.val()
        inside_center = solid_shape.isInside(inner_point)
        inside_wall   = solid_shape.isInside(outer_point)
    
        print(f"\n[Step 3 - Wall check] Center (0,0,0) inside solid: {inside_center} (expected False — opening)")
        print(f"[Step 3 - Wall check] Wall point (45,0,0) inside solid: {inside_wall} (expected True — wall material)")
        print(f"[Step 3 - Wall check] {'PASS' if not inside_center and inside_wall else 'MISMATCH: frame geometry wrong'}")
    
        # ----------------------------------------------------------------
        # Final object verification
        # ----------------------------------------------------------------
        TOL = 0.01
        bb = frame.val().BoundingBox()
    
        # Bounding box must match outer dimensions exactly
        assert abs(bb.xlen - outer_size) < TOL, \
            f"Outer X: expected {outer_size}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - outer_size) < TOL, \
            f"Outer Y: expected {outer_size}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - frame_height) < TOL, \
            f"Frame height: expected {frame_height}, got {bb.zlen:.4f}"
    
        # Volume: (100² - 80²) × 10 = (10000 - 6400) × 10 = 36000 mm³
        expected_vol = (outer_size**2 - inner_size**2) * frame_height
        actual_vol   = frame.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 10 planar faces
        # Top ring face (1) + Bottom ring face (1) + 4 outer side faces + 4 inner side faces = 10
        face_count = frame.faces().size()
        assert face_count == 10, \
            f"Face count: expected 10, got {face_count}"
    
        # All faces must be planar (no cylinders in a square frame)
        planar_count = frame.faces("%Plane").size()
        assert planar_count == 10, \
            f"Planar face count: expected 10, got {planar_count}"
    
        # No cylindrical faces
        cyl_count = frame.faces("%Cylinder").size()
        assert cyl_count == 0, \
            f"Cylindrical face count: expected 0, got {cyl_count}"
    
        # Center of mass should be at origin (symmetric frame)
        com = cq.Shape.centerOfMass(frame.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y:.4f}"
        assert abs(com.z) < TOL, f"CoM Z: expected 0, got {com.z:.4f}"
    
        # The center of the frame (opening) must NOT be solid material
        assert not frame.val().isInside((0.0, 0.0, 0.0)), \
            "Center (0,0,0) should be empty (inside the opening), but is reported as solid"
    
        # A point well inside a wall must BE solid material
        assert frame.val().isInside((45.0, 0.0, 0.0)), \
            "Wall point (45,0,0) should be inside solid material, but is not"
    
        # Inner edge count: 4 inner vertical edges + 4 outer vertical edges = 8 vertical edges
        vertical_edges = frame.edges("|Z").size()
        assert vertical_edges == 8, \
            f"Vertical edges: expected 8, got {vertical_edges}"
    
        print("\n[Final verification] All assertions PASSED ✓")
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00038614/gpt_generated.stl')
