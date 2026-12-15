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
        plate_x = 0.231564   # length in X
        plate_y = 0.028954   # width in Y
        plate_z = 0.926255   # height in Z (extrusion)
    
        hole_x = 0.12897     # hole width in X
        hole_z = 0.479215    # hole height in Z
        gap_z  = 0.005463    # gap from bottom of plate to bottom of hole
    
        translate = (-0.050509, -0.014477, 0.286873)
    
        # --- Step 1: Create base plate ---
        # Box centered at origin: X from -plate_x/2 to +plate_x/2,
        # Y from -plate_y/2 to +plate_y/2, Z from -plate_z/2 to +plate_z/2
        result = cq.Workplane("XY").box(plate_x, plate_y, plate_z)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_x * plate_y * plate_z
        print(f"[Step 1 - Base plate] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base plate] Expected: x={plate_x}, y={plate_y}, z={plate_z}")
        print(f"[Step 1 - Base plate] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - plate_x) < 1e-4 and abs(bb.ylen - plate_y) < 1e-4 and abs(bb.zlen - plate_z) < 1e-4 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut rectangular hole ---
        # The hole is in the XZ plane (width in X, height in Z).
        # We sketch on the front face (max Y face, normal +Y), then cut through all in -Y.
        # Hole center in X: 0 (centered on plate)
        # Hole bottom in Z: gap_z = 0.005463 from plate bottom
        # Plate bottom in Z: -plate_z/2
        # Hole bottom absolute Z: -plate_z/2 + gap_z
        # Hole center absolute Z: -plate_z/2 + gap_z + hole_z/2
    
        hole_center_z = -plate_z / 2 + gap_z + hole_z / 2
        hole_center_x = 0.0
    
        print(f"[Step 2 - Hole setup] hole_center_z = {hole_center_z:.6f}")
        print(f"[Step 2 - Hole setup] hole bottom Z = {-plate_z/2 + gap_z:.6f}, hole top Z = {-plate_z/2 + gap_z + hole_z:.6f}")
        print(f"[Step 2 - Hole setup] plate Z range: {-plate_z/2:.6f} to {plate_z/2:.6f}")
    
        # Select the front face (max Y), set workplane, move to hole center, draw rect, cut through
        result = (
            result
            .faces(">Y")
            .workplane()
            .center(hole_center_x, hole_center_z)
            .rect(hole_x, hole_z)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_vol = hole_x * plate_y * hole_z
        expected_vol_with_hole = plate_x * plate_y * plate_z - hole_vol
        print(f"[Step 2 - Hole cut] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Hole cut] Volume: {vol:.8f}")
        print(f"[Step 2 - Hole cut] Expected volume: {expected_vol_with_hole:.8f}")
        print(f"[Step 2 - Hole cut] Faces: {result.faces().size()} (expected ~10 for box with rect hole)")
        print(f"[Step 2 - Hole cut] {'PASS' if abs(vol - expected_vol_with_hole) < 1e-5 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Translate the entire part ---
        tx, ty, tz = translate
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # After translation, bounding box should shift by translate vector
        expected_xmin = -plate_x/2 + tx
        expected_ymin = -plate_y/2 + ty
        expected_zmin = -plate_z/2 + tz
        print(f"[Step 3 - Translate] BBox: xmin={bb.xmin:.6f}, ymin={bb.ymin:.6f}, zmin={bb.zmin:.6f}")
        print(f"[Step 3 - Translate] BBox: xmax={bb.xmax:.6f}, ymax={bb.ymax:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 3 - Translate] Expected xmin={expected_xmin:.6f}, ymin={expected_ymin:.6f}, zmin={expected_zmin:.6f}")
        print(f"[Step 3 - Translate] Volume: {vol:.8f} (should be unchanged from step 2)")
        print(f"[Step 3 - Translate] {'PASS' if abs(bb.xmin - expected_xmin) < 1e-4 and abs(bb.ymin - expected_ymin) < 1e-4 and abs(bb.zmin - expected_zmin) < 1e-4 else 'MISMATCH: translation wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box dimensions should be unchanged (translation doesn't change size)
        assert abs(bb.xlen - plate_x) < TOL, f"X length: expected {plate_x}, got {bb.xlen}"
        assert abs(bb.ylen - plate_y) < TOL, f"Y length: expected {plate_y}, got {bb.ylen}"
        assert abs(bb.zlen - plate_z) < TOL, f"Z length: expected {plate_z}, got {bb.zlen}"
    
        # Bounding box position after translation
        assert abs(bb.xmin - (-plate_x/2 + tx)) < TOL, f"xmin: expected {-plate_x/2 + tx:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.ymin - (-plate_y/2 + ty)) < TOL, f"ymin: expected {-plate_y/2 + ty:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.zmin - (-plate_z/2 + tz)) < TOL, f"zmin: expected {-plate_z/2 + tz:.6f}, got {bb.zmin:.6f}"
    
        # Volume check
        hole_vol = hole_x * plate_y * hole_z
        expected_vol_final = plate_x * plate_y * plate_z - hole_vol
        assert abs(vol - expected_vol_final) < 1e-5, f"Volume: expected {expected_vol_final:.8f}, got {vol:.8f}"
    
        # Face count: box has 6 faces, adding a rectangular through-hole adds 4 more faces (4 walls of hole)
        # but removes 2 partial faces (front and back) and adds 2 partial faces + 4 side faces = 10 total
        face_count = result.faces().size()
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        # Check hole exists: a point inside the hole region should NOT be inside the solid
        # Hole center in world coords after translation:
        hole_world_x = hole_center_x + tx
        hole_world_y = 0 + ty  # center of Y
        hole_world_z = hole_center_z + tz
        solid_shape = result.val()
        point_in_hole = cq.Vector(hole_world_x, hole_world_y, hole_world_z)
        assert not solid_shape.isInside(point_in_hole), f"Point {point_in_hole} should be inside hole (not solid)"
    
        # Check a point in the solid material (outside hole region) IS inside
        # Use a point near the top of the plate (above the hole)
        solid_point_z = plate_z/2 - 0.01 + tz  # near top
        solid_point = cq.Vector(0 + tx, 0 + ty, solid_point_z)
        assert solid_shape.isInside(solid_point), f"Point {solid_point} should be inside solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00684686/gpt_generated.stl')
