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
        square_side   = 50.0   # square plate side length (mm)
        plate_height  = 2.0    # plate thickness (mm)
        rect_w        = 5.0    # tiny rectangle width (mm)
        rect_h        = 3.0    # tiny rectangle height (mm)
    
        # --- Step 1: Create the square plate (50 x 50 x 2) ---
        result = cq.Workplane("XY").box(square_side, square_side, plate_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = square_side * square_side * plate_height
        face_count = result.faces().size()
        print(f"[Step 1 - Square plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Square plate] Expected:    x={square_side:.2f}, y={square_side:.2f}, z={plate_height:.2f}")
        print(f"[Step 1 - Square plate] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 1 - Square plate] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Square plate] {'PASS' if abs(bb.xlen - square_side) < 0.01 and abs(bb.ylen - square_side) < 0.01 and abs(bb.zlen - plate_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Square plate] {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 1 - Square plate] {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
    
        # --- Step 2: Cut a tiny rectangle through the center ---
        # Select the top face, create a workplane, draw the small rectangle, cut through all
        result = (
            result
            .faces(">Z").workplane()
            .rect(rect_w, rect_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = rect_w * rect_h * plate_height
        expected_vol2 = expected_vol - hole_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Rect cutout] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Rect cutout] Expected:    x={square_side:.2f}, y={square_side:.2f}, z={plate_height:.2f}")
        print(f"[Step 2 - Rect cutout] Volume: {vol2:.4f} (expected: {expected_vol2:.4f})")
        print(f"[Step 2 - Rect cutout] Total faces: {face_count2}")
        print(f"[Step 2 - Rect cutout] Planar faces: {plane_faces}")
        print(f"[Step 2 - Rect cutout] Cylindrical faces: {cyl_faces} (expected: 0 — rect hole has no curved faces)")
        # A box (6 faces) + rectangular hole adds 4 inner wall faces + top/bottom gain inner loops
        # So total planar faces = 6 (original) + 4 (inner walls of rect hole) = 10
        print(f"[Step 2 - Rect cutout] {'PASS' if abs(bb2.xlen - square_side) < 0.01 and abs(bb2.ylen - square_side) < 0.01 and abs(bb2.zlen - plate_height) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Rect cutout] {'PASS' if abs(vol2 - expected_vol2) < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Rect cutout] {'PASS' if cyl_faces == 0 else 'MISMATCH: unexpected cylindrical faces'}")
    
        # --- Step 3: Verify the hole is truly through (center point should NOT be inside solid) ---
        center_inside = result.val().isInside((0, 0, 0))
        print(f"\n[Step 3 - Hole check] Center (0,0,0) inside solid: {center_inside} (expected: False — it's in the hole)")
        print(f"[Step 3 - Hole check] {'PASS' if not center_inside else 'MISMATCH: center should be empty (hole)'}")
    
        # A point clearly inside the plate material (offset from center)
        material_inside = result.val().isInside((20, 20, 0))
        print(f"[Step 3 - Hole check] Point (20,20,0) inside solid: {material_inside} (expected: True — solid material)")
        print(f"[Step 3 - Hole check] {'PASS' if material_inside else 'MISMATCH: point should be inside solid'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box must match the original square plate (hole doesn't change outer dims)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - square_side) < TOL, \
            f"X dimension: expected {square_side}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - square_side) < TOL, \
            f"Y dimension: expected {square_side}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - plate_height) < TOL, \
            f"Z dimension: expected {plate_height}, got {bb_final.zlen}"
    
        # Volume: square plate minus the rectangular through-hole
        final_vol = result.val().Volume()
        expected_final_vol = square_side * square_side * plate_height - rect_w * rect_h * plate_height
        assert abs(final_vol - expected_final_vol) < TOL, \
            f"Volume: expected {expected_final_vol:.4f}, got {final_vol:.4f}"
    
        # No cylindrical faces — the hole is rectangular
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # All faces must be planar
        assert result.faces("%Plane").size() == result.faces().size(), \
            f"All faces should be planar: total={result.faces().size()}, planar={result.faces('%Plane').size()}"
    
        # The center of the hole (0, 0, 0) must NOT be inside the solid
        assert not result.val().isInside((0.0, 0.0, 0.0)), \
            "Center point (0,0,0) should be inside the hole (empty), not the solid"
    
        # A point well within the plate material must be inside the solid
        assert result.val().isInside((20.0, 20.0, 0.0)), \
            "Point (20,20,0) should be inside the solid plate material"
    
        # The plate must have exactly 1 solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00037161/gpt_generated.stl')
