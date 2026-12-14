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
        rect_length = 80.0   # longer side (X direction)
        rect_width  = 40.0   # shorter side (Y direction)
        rect_height = 10.0   # extrusion height (Z direction)
        semi_radius = 15.0   # semi-circle radius (fits within half-width=20)
    
        # --- Step 1: Create rectangular base ---
        result = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        face_count = result.faces().size()
        print(f"[Step 1 - Rect Base] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Rect Base] Expected: {rect_length} x {rect_width} x {rect_height}")
        print(f"[Step 1 - Rect Base] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Rect Base] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Rect Base] {'PASS' if abs(bb.xlen - rect_length) < 0.01 and abs(bb.ylen - rect_width) < 0.01 and abs(bb.zlen - rect_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Rect Base] Volume {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        # --- Step 2: Draw semi-circle on top face ---
        # The flat edge of the semi-circle lies along the X-axis (longer side).
        # Semi-circle is centered at origin of the top face workplane.
        # Profile:
        #   - Start at (-semi_radius, 0)
        #   - Arc through (0, semi_radius) to (semi_radius, 0)  [dome in +Y]
        #   - close() draws the flat line back from (semi_radius, 0) to (-semi_radius, 0)
        #
        # This correctly forms a closed semi-circular wire with no zero-length edges.
    
        result = (
            result
            .faces(">Z").workplane()
            .moveTo(-semi_radius, 0)
            .threePointArc((0, semi_radius), (semi_radius, 0))
            .close()
            .cutBlind(-rect_height)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        solid_vol = rect_length * rect_width * rect_height
        semi_vol = 0.5 * math.pi * semi_radius**2 * rect_height
        expected_vol_after_cut = solid_vol - semi_vol
        print(f"[Step 2 - Semi-circle Cut] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Semi-circle Cut] Volume: {vol:.2f} (expected ~{expected_vol_after_cut:.2f})")
        print(f"[Step 2 - Semi-circle Cut] Faces: {face_count} (expected: 8)")
        print(f"[Step 2 - Semi-circle Cut] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Semi-circle Cut] BBox X {'PASS' if abs(bb.xlen - rect_length) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Semi-circle Cut] BBox Y {'PASS' if abs(bb.ylen - rect_width) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Semi-circle Cut] BBox Z {'PASS' if abs(bb.zlen - rect_height) < 0.01 else 'MISMATCH'}")
        vol_ratio = abs(vol - expected_vol_after_cut) / expected_vol_after_cut
        print(f"[Step 2 - Semi-circle Cut] Volume ratio error: {vol_ratio:.4f} {'PASS' if vol_ratio < 0.02 else 'MISMATCH'}")
        print(f"[Step 2 - Semi-circle Cut] Cyl faces {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box should still match the original rectangle dimensions
        # (semi-circle is fully inside the rectangle footprint)
        assert abs(bb.xlen - rect_length) < TOL, \
            f"BBox X: expected {rect_length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - rect_width) < TOL, \
            f"BBox Y: expected {rect_width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - rect_height) < TOL, \
            f"BBox Z: expected {rect_height}, got {bb.zlen:.4f}"
    
        # Volume: rectangle minus semi-cylinder
        solid_vol = rect_length * rect_width * rect_height
        semi_vol = 0.5 * math.pi * semi_radius**2 * rect_height
        expected_vol = solid_vol - semi_vol
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Must have exactly 1 cylindrical face (curved wall of the semi-circle cutout)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, \
            f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # The semi-circle cutout region should NOT be solid material
        # Point at center of semi-circle dome (0, semi_radius/2, rect_height/2)
        test_point_inside_cut = (0, semi_radius / 2, rect_height / 2)
        shape = result.val()
        is_inside = shape.isInside(test_point_inside_cut)
        assert not is_inside, \
            f"Point {test_point_inside_cut} should be inside the cutout (void), but isInside={is_inside}"
    
        # A point clearly in the solid region (negative Y side, away from semi-circle)
        test_point_solid = (0, -rect_width / 4, rect_height / 2)
        is_inside_solid = shape.isInside(test_point_solid)
        assert is_inside_solid, \
            f"Point {test_point_solid} should be inside the solid, but isInside={is_inside_solid}"
    
        # A point at the far end of the rectangle (away from semi-circle) should be solid
        test_point_far = (rect_length / 3, rect_width / 4, rect_height / 2)
        is_inside_far = shape.isInside(test_point_far)
        assert is_inside_far, \
            f"Point {test_point_far} should be inside the solid, but isInside={is_inside_far}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00995759/gpt_generated.stl')
