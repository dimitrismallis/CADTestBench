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
        length = 1.5
        width  = 1.02857
        height = 0.17143
        hole_diameter = 0.095635
        hole_radius   = hole_diameter / 2.0
        inset_x = 0.263507   # inset from edge along length
        inset_y = 0.219429   # inset from edge along width
    
        # Hole center positions (relative to box center):
        half_len = length / 2.0       # 0.75
        half_wid = width  / 2.0       # 0.514285
        hole_cx  = half_len - inset_x  # 0.486493
        hole_cy  = half_wid - inset_y  # 0.294856
    
        # Construction rectangle for hole placement:
        rect_x = 2.0 * hole_cx   # 0.972986
        rect_y = 2.0 * hole_cy   # 0.589712
    
        print(f"[Params] Box: {length} x {width} x {height}")
        print(f"[Params] Hole diameter: {hole_diameter}, radius: {hole_radius:.6f}")
        print(f"[Params] Hole centers at ±{hole_cx:.6f} (X), ±{hole_cy:.6f} (Y)")
        print(f"[Params] Construction rect: {rect_x:.6f} x {rect_y:.6f}")
    
        # --- Step 1: Create the base rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"\n[Step 1 - Base Box] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base Box] Expected:    x={length}, y={width}, z={height}")
        print(f"[Step 1 - Base Box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base Box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Box] X {'PASS' if abs(bb.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Y {'PASS' if abs(bb.ylen - width)  < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Z {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Volume {'PASS' if abs(vol - expected_vol) < 0.0001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Faces {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Add four corner holes through the top face ---
        result = (
            result
            .faces(">Z").workplane()
            .rect(rect_x, rect_y, forConstruction=True)
            .vertices()
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol_each = math.pi * hole_radius**2 * height
        expected_vol2 = expected_vol - 4.0 * hole_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        circ_edges = result.edges("%Circle").size()
        print(f"\n[Step 2 - Holes] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 4)")
        print(f"[Step 2 - Holes] Total faces: {total_faces} (expected: 10)")
        print(f"[Step 2 - Holes] Circular edges: {circ_edges} (expected: 8 = 2 per hole x 4 holes)")
        print(f"[Step 2 - Holes] BBox unchanged X {'PASS' if abs(bb2.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] BBox unchanged Y {'PASS' if abs(bb2.ylen - width)  < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] BBox unchanged Z {'PASS' if abs(bb2.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.0001 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Cyl faces {'PASS' if cyl_faces == 4 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Circular edges {'PASS' if circ_edges == 8 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Total faces {'PASS' if total_faces == 10 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL     = 0.001
        TOL_VOL = 0.0005
    
        # Bounding box dimensions
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_f.xlen:.6f}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_f.ylen:.6f}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_f.zlen:.6f}"
    
        # Bounding box center should be at origin (box is centered)
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Box center X: expected 0, got {center.x:.6f}"
        assert abs(center.y) < TOL, f"Box center Y: expected 0, got {center.y:.6f}"
        assert abs(center.z) < TOL, f"Box center Z: expected 0, got {center.z:.6f}"
    
        # Volume: box minus 4 cylindrical through-holes
        vol_f = result.val().Volume()
        hole_vol_total = 4.0 * math.pi * hole_radius**2 * height
        expected_vol_f = length * width * height - hole_vol_total
        assert abs(vol_f - expected_vol_f) < TOL_VOL, \
            f"Volume: expected {expected_vol_f:.6f}, got {vol_f:.6f}"
    
        # Cylindrical faces: one per hole = 4
        cyl_f = result.faces("%Cylinder").size()
        assert cyl_f == 4, \
            f"Cylindrical faces: expected 4, got {cyl_f}"
    
        # Total faces: 6 box faces + 4 cylindrical hole walls = 10
        # (through-holes: top and bottom faces each have 4 circular cutouts but remain single faces)
        total_f = result.faces().size()
        assert total_f == 10, \
            f"Total faces: expected 10, got {total_f}"
    
        # Circular edges: 2 per hole (top + bottom circle) × 4 holes = 8
        circ_e = result.edges("%Circle").size()
        assert circ_e == 8, \
            f"Circular edges: expected 8, got {circ_e}"
    
        # Containment checks using isInside
        solid = result.val()
    
        # Point at the center of the solid (midplane, center XY) — must be inside
        interior_point = (0.0, 0.0, 0.0)
        assert solid.isInside(interior_point, tolerance=1e-4), \
            f"Point at solid center {interior_point} should be inside solid"
    
        # Point at the center of a hole (midplane Z) — must be outside (it's a void)
        hole_center_point = (hole_cx, hole_cy, 0.0)
        assert not solid.isInside(hole_center_point, tolerance=1e-4), \
            f"Point at hole center {hole_center_point} should be outside solid (it's a hole)"
    
        # Point at the negative hole corner — also outside
        hole_center_neg = (-hole_cx, -hole_cy, 0.0)
        assert not solid.isInside(hole_center_neg, tolerance=1e-4), \
            f"Point at negative hole center {hole_center_neg} should be outside solid (it's a hole)"
    
        # Point between holes (near center) — must be inside
        between_holes = (0.1, 0.1, 0.0)
        assert solid.isInside(between_holes, tolerance=1e-4), \
            f"Point between holes {between_holes} should be inside solid"
    
        # Point outside the box entirely — must be outside
        outside_point = (length, width, height)
        assert not solid.isInside(outside_point, tolerance=1e-4), \
            f"Point outside box {outside_point} should be outside solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00006578/gpt_generated.stl')
