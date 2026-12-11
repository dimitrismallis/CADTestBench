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
        # Parallelogram vertices (in XY plane):
        # Bottom-left: (0,0), Bottom-right: (6,0), Top-right: (8,4), Top-left: (2,4)
        # Base = 6, Height = 4, Shear offset = 2
        extrude_height = 3.0
    
        # Square hole parameters: 2x2, centered at parallelogram centroid (4, 2)
        sq_size = 2.0
        sq_cx = 4.0  # centroid x of parallelogram
        sq_cy = 2.0  # centroid y of parallelogram
    
        # --- Step 1: Sketch and extrude the parallelogram ---
        # Use lineTo to draw the parallelogram profile
        parallelogram = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(6, 0)
            .lineTo(8, 4)
            .lineTo(2, 4)
            .close()
            .extrude(extrude_height)
        )
    
        # --- Debug: Step 1 ---
        bb = parallelogram.val().BoundingBox()
        vol = parallelogram.val().Volume()
        face_count = parallelogram.faces().size()
        # Parallelogram area = base * height = 6 * 4 = 24, volume = 24 * 3 = 72
        expected_vol = 6 * 4 * extrude_height  # = 72
        print(f"[Step 1 - Parallelogram Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Parallelogram Extrude] Expected BBox: x=8.00, y=4.00, z=3.00")
        print(f"[Step 1 - Parallelogram Extrude] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Parallelogram Extrude] Face count: {face_count} (expected 6: top, bottom, 4 sides)")
        print(f"[Step 1 - Parallelogram Extrude] BBox PASS: {abs(bb.xlen-8)<0.01 and abs(bb.ylen-4)<0.01 and abs(bb.zlen-3)<0.01}")
        print(f"[Step 1 - Parallelogram Extrude] Volume PASS: {abs(vol - expected_vol) < 0.01}")
    
        # --- Step 2: Cut a square hole through the parallelogram ---
        # Select the top face, place workplane, draw square centered at (sq_cx, sq_cy)
        # The square center in the workplane coordinate system:
        # The top face workplane origin is projected from the previous origin (0,0,0) onto the top face
        # We need to position the square at the centroid of the parallelogram (4, 2) in XY
        # Using .workplane() on top face and then .center() to move to centroid
        result = (
            parallelogram
            .faces(">Z")
            .workplane()
            .center(sq_cx, sq_cy)
            .rect(sq_size, sq_size)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        sq_hole_vol = sq_size * sq_size * extrude_height  # 2*2*3 = 12
        expected_vol2 = expected_vol - sq_hole_vol  # 72 - 12 = 60
        print(f"\n[Step 2 - Square Hole Cut] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Square Hole Cut] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Square Hole Cut] Total faces: {face_count2}")
        print(f"[Step 2 - Square Hole Cut] Planar faces: {plane_faces} (expected 10: top, bottom, 4 para sides, 4 square hole walls)")
        print(f"[Step 2 - Square Hole Cut] Cylindrical faces: {cyl_faces} (expected 0, square hole has flat walls)")
        print(f"[Step 2 - Square Hole Cut] BBox unchanged PASS: {abs(bb2.xlen-8)<0.01 and abs(bb2.ylen-4)<0.01 and abs(bb2.zlen-3)<0.01}")
        print(f"[Step 2 - Square Hole Cut] Volume PASS: {abs(vol2 - expected_vol2) < 0.1}")
    
        # --- Step 3: Verify the square hole exists by checking interior points ---
        shape = result.val()
        # Point inside the square hole (should NOT be inside the solid)
        hole_point_inside = cq.Vector(sq_cx, sq_cy, extrude_height / 2)
        # Point in the solid body (outside the hole, inside the parallelogram)
        solid_point = cq.Vector(1.0, 1.0, extrude_height / 2)
    
        hole_check = shape.isInside(hole_point_inside)
        solid_check = shape.isInside(solid_point)
        print(f"\n[Step 3 - Hole Verification]")
        print(f"[Step 3] Point at hole center ({sq_cx},{sq_cy},{extrude_height/2}) isInside: {hole_check} (expected False - it's a hole)")
        print(f"[Step 3] Point in solid body (1,1,{extrude_height/2}) isInside: {solid_check} (expected True)")
        print(f"[Step 3] Hole check PASS: {not hole_check}")
        print(f"[Step 3] Solid check PASS: {solid_check}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # Bounding box: parallelogram spans x=[0,8], y=[0,4], z=[0,3]
        assert abs(bb_final.xlen - 8.0) < TOL, f"BBox X: expected 8.0, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - 4.0) < TOL, f"BBox Y: expected 4.0, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - extrude_height) < TOL, f"BBox Z: expected {extrude_height}, got {bb_final.zlen:.4f}"
    
        # Volume: parallelogram volume minus square hole volume
        expected_final_vol = (6 * 4 * extrude_height) - (sq_size * sq_size * extrude_height)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) < 0.1, \
            f"Volume: expected {expected_final_vol:.2f}, got {actual_vol:.4f}"
    
        # Face count: 6 (parallelogram solid) + 4 (square hole inner walls) = 10
        # top face gets a hole so it's still 1 face with inner wire, bottom same
        # Actually: top(1) + bottom(1) + 4 para sides + 4 square hole walls = 10
        actual_faces = result.faces().size()
        assert actual_faces == 10, f"Face count: expected 10, got {actual_faces}"
    
        # No cylindrical faces (square hole has flat walls)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # All faces should be planar
        assert result.faces("%Plane").size() == 10, \
            f"Planar faces: expected 10, got {result.faces('%Plane').size()}"
    
        # The hole center should NOT be inside the solid
        assert not shape.isInside(hole_point_inside), \
            f"Hole center point should be outside solid (it's a hole), but isInside returned True"
    
        # A point clearly in the solid body should be inside
        assert shape.isInside(solid_point), \
            f"Solid body point should be inside solid, but isInside returned False"
    
        # The solid should have exactly 1 solid body
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        print(f"\n[Final Verification] All assertions PASSED!")
        print(f"[Final Verification] Parallelogram with square through-hole created successfully.")
        print(f"[Final Verification] BBox: {bb_final.xlen:.2f} x {bb_final.ylen:.2f} x {bb_final.zlen:.2f}")
        print(f"[Final Verification] Volume: {actual_vol:.4f} (parallelogram {6*4*3:.1f} - square hole {sq_size**2*extrude_height:.1f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00039365/gpt_generated.stl')
