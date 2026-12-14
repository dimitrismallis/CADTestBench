import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        rect_length = 80.0   # X dimension
        rect_width  = 50.0   # Y dimension
        rect_height = 5.0    # Z dimension (thickness)
        cut_size    = 10.0   # square cutout side length
    
        # --- Step 1: Create the base rectangular plate ---
        result = cq.Workplane("XY").box(rect_length, rect_width, rect_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base plate] Expected:    x={rect_length:.2f}, y={rect_width:.2f}, z={rect_height:.2f}")
        print(f"[Step 1 - Base plate] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - rect_length) < 0.01 and abs(bb.ylen - rect_width) < 0.01 and abs(bb.zlen - rect_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut four square notches at each corner ---
        # The rectangle is centered at origin.
        # Each cutout is 10×10, centered so its outer edges align with the rectangle edges.
        # Corner center offsets: x = ±(rect_length/2 - cut_size/2), y = ±(rect_width/2 - cut_size/2)
        cx = rect_length / 2 - cut_size / 2   # 35.0
        cy = rect_width  / 2 - cut_size / 2   # 20.0
    
        corner_positions = [
            ( cx,  cy),
            (-cx,  cy),
            ( cx, -cy),
            (-cx, -cy),
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(corner_positions)
            .rect(cut_size, cut_size)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cut_vol_each = cut_size * cut_size * rect_height
        expected_vol2 = expected_vol - 4 * cut_vol_each
        face_count = result.faces().size()
        # Face count reasoning:
        # - Box starts with 6 faces (top, bottom, 4 sides)
        # - Each corner cut removes a corner from top, bottom, and 2 adjacent side faces
        #   but those faces remain as single (now L-shaped) faces in OCCT
        # - Each corner cut adds 2 new interior wall faces (the two newly exposed cut walls)
        # - 4 cutouts × 2 new walls = 8 new faces
        # - Total: 6 + 8 = 14 faces
        expected_faces = 14
        print(f"\n[Step 2 - Corner cutouts] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Corner cutouts] Expected BB: x={rect_length:.2f}, y={rect_width:.2f}, z={rect_height:.2f}")
        print(f"[Step 2 - Corner cutouts] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Corner cutouts] Face count: {face_count} (expected: {expected_faces})")
        print(f"[Step 2 - Corner cutouts] Volume check: {'PASS' if abs(vol2 - expected_vol2) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Corner cutouts] BB check: {'PASS' if abs(bb2.xlen - rect_length) < 0.01 and abs(bb2.ylen - rect_width) < 0.01 and abs(bb2.zlen - rect_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Corner cutouts] Face count check: {'PASS' if face_count == expected_faces else 'MISMATCH'}")
    
        # --- Debug: Verify cutouts exist by checking interior points ---
        shape = result.val()
        inside_cutout = shape.isInside((cx, cy, rect_height / 2))
        inside_body   = shape.isInside((0, 0, rect_height / 2))
        print(f"[Step 2 - Corner cutouts] Point inside cutout (should be False): {inside_cutout} {'PASS' if not inside_cutout else 'MISMATCH'}")
        print(f"[Step 2 - Corner cutouts] Point inside body center (should be True): {inside_body} {'PASS' if inside_body else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box should still match the original rectangle dimensions
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - rect_length) < TOL, \
            f"X dimension: expected {rect_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - rect_width) < TOL, \
            f"Y dimension: expected {rect_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - rect_height) < TOL, \
            f"Z dimension: expected {rect_height}, got {bb_final.zlen}"
    
        # Volume: base minus 4 corner cutouts
        vol_final = result.val().Volume()
        expected_vol_final = rect_length * rect_width * rect_height - 4 * cut_size * cut_size * rect_height
        assert abs(vol_final - expected_vol_final) < TOL, \
            f"Volume: expected {expected_vol_final:.2f}, got {vol_final:.2f}"
    
        # The solid should contain the center point
        assert shape.isInside((0, 0, rect_height / 2)), \
            "Center of plate should be inside the solid"
    
        # The corner cutout centers should NOT be inside the solid
        for (px, py) in corner_positions:
            assert not shape.isInside((px, py, rect_height / 2)), \
                f"Corner cutout at ({px}, {py}) should be empty (not inside solid)"
    
        # There should be exactly 1 solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Face count: 6 (base box) + 4 cutouts × 2 new interior walls = 14
        # Each corner cut keeps top/bottom/side faces intact (just reshapes them)
        # and adds exactly 2 new planar wall faces per cutout
        assert face_count == 14, \
            f"Expected 14 faces (6 base + 4×2 cutout walls), got {face_count}"
    
        # All faces should be planar (no cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        print(f"\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"  Bounding box: {bb_final.xlen:.2f} x {bb_final.ylen:.2f} x {bb_final.zlen:.2f}")
        print(f"  Volume: {vol_final:.2f} (expected: {expected_vol_final:.2f})")
        print(f"  Face count: {face_count} (6 base + 4×2 cutout walls)")
        print(f"  Cylindrical faces: {cyl_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670274/gpt_generated.stl')
