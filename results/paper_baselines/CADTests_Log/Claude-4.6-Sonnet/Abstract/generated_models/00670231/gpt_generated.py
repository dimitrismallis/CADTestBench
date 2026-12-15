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
        rect_length = 100.0   # X dimension
        rect_width  = 60.0    # Y dimension
        rect_height = 10.0    # Z (extrusion) dimension
        hole_diameter = 20.0  # diameter of the circular hole
        hole_offset_x = -10.0 # negative X = shifted left of center
    
        # --- Step 1: Create rectangle and extrude ---
        result = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        face_count = result.faces().size()
        print(f"[Step 1 - Extruded Rectangle] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Extruded Rectangle] Expected:    x={rect_length:.2f}, y={rect_width:.2f}, z={rect_height:.2f}")
        print(f"[Step 1 - Extruded Rectangle] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Extruded Rectangle] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Extruded Rectangle] BBox {'PASS' if abs(bb.xlen - rect_length) < 0.01 and abs(bb.ylen - rect_width) < 0.01 and abs(bb.zlen - rect_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Extruded Rectangle] Volume {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 1 - Extruded Rectangle] Faces {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
    
        # --- Step 2: Add circular hole offset to the left of center ---
        # Hole center at (hole_offset_x, 0) on the top face
        # hole_offset_x = -10 means 10mm left of center → closer to left edge (-50) than right edge (+50)
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(hole_offset_x, 0)
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * (hole_diameter / 2) ** 2 * rect_height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        face_count2 = result.faces().size()
        print(f"\n[Step 2 - Circular Hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Circular Hole] Expected:    x={rect_length:.2f}, y={rect_width:.2f}, z={rect_height:.2f}")
        print(f"[Step 2 - Circular Hole] Volume: {vol2:.4f} (expected: {expected_vol2:.4f})")
        print(f"[Step 2 - Circular Hole] Cylindrical faces: {cyl_faces} (expected: 1 for one hole)")
        print(f"[Step 2 - Circular Hole] Total faces: {face_count2} (expected: 8 = 6 box faces + 2 annular rings from hole)")
        print(f"[Step 2 - Circular Hole] BBox {'PASS' if abs(bb2.xlen - rect_length) < 0.01 and abs(bb2.ylen - rect_width) < 0.01 and abs(bb2.zlen - rect_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 2 - Circular Hole] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.1 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Circular Hole] Cyl faces {'PASS' if cyl_faces == 1 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Debug: Verify hole position (left-of-center check) ---
        # The hole center should be at x = hole_offset_x (negative = left of center)
        # Check: distance from hole center to left edge < distance to right edge
        hole_center_x = hole_offset_x  # by construction
        dist_to_left  = hole_center_x - (-rect_length / 2)   # hole_center_x - left_edge
        dist_to_right = (rect_length / 2) - hole_center_x    # right_edge - hole_center_x
        print(f"\n[Step 2 - Hole Position] Hole center X: {hole_center_x:.2f}")
        print(f"[Step 2 - Hole Position] Distance to left edge:  {dist_to_left:.2f}")
        print(f"[Step 2 - Hole Position] Distance to right edge: {dist_to_right:.2f}")
        print(f"[Step 2 - Hole Position] Hole closer to left: {'PASS' if dist_to_left < dist_to_right else 'MISMATCH: hole not closer to left'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        hole_vol_final = math.pi * (hole_diameter / 2) ** 2 * rect_height
        expected_vol_final = rect_length * rect_width * rect_height - hole_vol_final
    
        # Bounding box should still match the original rectangle dimensions
        assert abs(bb_final.xlen - rect_length) < TOL, \
            f"X dimension: expected {rect_length}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - rect_width) < TOL, \
            f"Y dimension: expected {rect_width}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - rect_height) < TOL, \
            f"Z dimension: expected {rect_height}, got {bb_final.zlen:.4f}"
    
        # Volume: solid box minus cylindrical hole
        assert abs(vol_final - expected_vol_final) < 0.5, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # Exactly one cylindrical face (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Total face count: 6 (box) - 2 (top/bottom where hole punches through) + 2 (annular rings) + 1 (cylinder) = 7
        # Actually: 4 side faces + 1 top (with hole) + 1 bottom (with hole) + 1 cylinder wall = 7
        assert result.faces().size() == 7, \
            f"Total faces: expected 7, got {result.faces().size()}"
    
        # Hole is closer to left edge than right edge
        # Use facesIntersectedByLine to confirm hole exists at the offset position
        solid = result.val()
        # Point inside the hole (at hole center, mid-height)
        hole_check_point = (hole_offset_x, 0, rect_height / 2)
        # A point clearly to the right of center should be inside the solid
        right_of_center = (30.0, 0, rect_height / 2)
        assert solid.isInside(right_of_center), \
            f"Point at x=30 (right of center) should be inside solid"
        # The hole center point should NOT be inside the solid (it's air)
        assert not solid.isInside(hole_check_point), \
            f"Point at hole center ({hole_offset_x}, 0, {rect_height/2}) should be outside solid (inside hole)"
    
        # Confirm hole is closer to left: distance from hole center to left edge < distance to right edge
        assert dist_to_left < dist_to_right, \
            f"Hole should be closer to left edge: dist_left={dist_to_left:.2f}, dist_right={dist_to_right:.2f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670231/gpt_generated.stl')
