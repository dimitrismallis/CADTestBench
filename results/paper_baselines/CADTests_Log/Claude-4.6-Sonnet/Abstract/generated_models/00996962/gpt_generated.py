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
        plate_width  = 60.0   # X dimension
        plate_depth  = 20.0   # Y dimension (thickness/depth)
        plate_height = 90.0   # Z dimension (height); width = 2/3 * height
        slot_width   = 10.0   # X dimension of the slot
        # slot runs full height (Z) and full depth (Y) — through the centerline
    
        # Verify ratio
        print(f"[Params] width/height ratio = {plate_width/plate_height:.4f} (expected ~0.6667)")
    
        # --- Step 1: Sketch and extrude the base rectangular plate ---
        # Box centered at origin: X in [-30,30], Y in [-10,10], Z in [-45,45]
        result = cq.Workplane("XY").box(plate_width, plate_depth, plate_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_width * plate_depth * plate_height
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base plate] Expected:    x={plate_width:.2f}, y={plate_depth:.2f}, z={plate_height:.2f}")
        print(f"[Step 1 - Base plate] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - plate_width) < 0.01 and abs(bb.ylen - plate_depth) < 0.01 and abs(bb.zlen - plate_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Select the front face (minimum Y face) and set up workplane ---
        # The front face is at Y = -plate_depth/2 = -10
        # We'll work on this face to sketch the slot rectangle
        front_face_wp = result.faces("<Y").workplane()
    
        # --- Debug: Step 2 ---
        # Check the front face center
        front_face = result.faces("<Y")
        fc = front_face.val().Center()
        print(f"[Step 2 - Front face] Center: ({fc.x:.2f}, {fc.y:.2f}, {fc.z:.2f})")
        print(f"[Step 2 - Front face] Expected center: (0.00, {-plate_depth/2:.2f}, 0.00)")
        print(f"[Step 2 - Front face] {'PASS' if abs(fc.x) < 0.01 and abs(fc.y - (-plate_depth/2)) < 0.01 and abs(fc.z) < 0.01 else 'MISMATCH: front face center wrong'}")
    
        # --- Step 3: Sketch the slot rectangle on the front face and cut through ---
        # The slot rectangle: slot_width wide (X), plate_height tall (Z)
        # Centered at (0, 0) in the workplane (which maps to x=0, z=0 in world coords)
        # Cut through the full depth (cutThruAll cuts in the workplane normal direction = Y)
        result = (
            result
            .faces("<Y").workplane()
            .rect(slot_width, plate_height)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        slot_vol = slot_width * plate_depth * plate_height
        expected_vol_after_cut = plate_width * plate_depth * plate_height - slot_vol
        face_count = result.faces().size()
        print(f"[Step 3 - Slot cut] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Slot cut] Expected BB: x={plate_width:.2f}, y={plate_depth:.2f}, z={plate_height:.2f}")
        print(f"[Step 3 - Slot cut] Volume: {vol:.2f} (expected: {expected_vol_after_cut:.2f})")
        print(f"[Step 3 - Slot cut] Face count: {face_count}")
        # A box with a rectangular slot through it:
        # Original 6 faces, slot adds: 2 side walls (|X faces of slot) + 2 front/back openings replaced
        # Actually: 4 original side faces remain (top, bottom, left-part, right-part of front/back)
        # + 2 new inner vertical walls of slot + front/back faces split into 2 each
        # Expected faces: 4 (top, bottom, left, right outer) + 2 (front split into 2) + 2 (back split into 2) + 2 (inner slot walls) = 10
        print(f"[Step 3 - Slot cut] {'PASS' if abs(vol - expected_vol_after_cut) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Verify slot is centered and goes through ---
        # Check that a point inside the slot region is NOT inside the solid
        solid_shape = result.val()
        # Point in the center of the slot (should be empty/outside)
        slot_center_point = (0, 0, 0)  # center of plate, inside slot
        is_inside = solid_shape.isInside(slot_center_point)
        print(f"[Step 4 - Slot verification] Point {slot_center_point} inside solid: {is_inside} (expected: False — slot is empty)")
        print(f"[Step 4 - Slot verification] {'PASS' if not is_inside else 'MISMATCH: slot center should be empty'}")
    
        # Point outside the slot but inside the plate (should be inside solid)
        plate_solid_point = (25, 0, 0)  # far right, center height, center depth
        is_inside_plate = solid_shape.isInside(plate_solid_point)
        print(f"[Step 4 - Slot verification] Point {plate_solid_point} inside solid: {is_inside_plate} (expected: True — plate material)")
        print(f"[Step 4 - Slot verification] {'PASS' if is_inside_plate else 'MISMATCH: plate material point should be inside'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box should still match the original plate dimensions
        assert abs(bb.xlen - plate_width) < TOL, \
            f"BB X: expected {plate_width}, got {bb.xlen}"
        assert abs(bb.ylen - plate_depth) < TOL, \
            f"BB Y: expected {plate_depth}, got {bb.ylen}"
        assert abs(bb.zlen - plate_height) < TOL, \
            f"BB Z: expected {plate_height}, got {bb.zlen}"
    
        # Volume: plate minus slot
        slot_vol = slot_width * plate_depth * plate_height
        expected_vol = plate_width * plate_depth * plate_height - slot_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Width is 2/3 of height
        assert abs(plate_width / plate_height - 2.0/3.0) < TOL, \
            f"Width/height ratio: expected {2/3:.4f}, got {plate_width/plate_height:.4f}"
    
        # Slot center should be empty (not inside solid)
        assert not result.val().isInside((0, 0, 0)), \
            "Slot center (0,0,0) should be empty but is inside solid"
    
        # Plate material on the sides should be solid
        assert result.val().isInside((25, 0, 0)), \
            "Point (25,0,0) should be inside solid plate material"
        assert result.val().isInside((-25, 0, 0)), \
            "Point (-25,0,0) should be inside solid plate material"
    
        # The slot should be open on front and back (Y faces)
        # Check that a point in the slot at the front face Y is outside
        assert not result.val().isInside((0, -plate_depth/2 + 0.5, 0)), \
            "Point in slot near front face should be empty"
    
        # Face count: should be more than 6 (slot adds faces)
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count should be > 6 after slot cut, got {face_count}"
    
        # Cylindrical faces: none expected (all rectangular geometry)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"No cylindrical faces expected, got {cyl_faces}"
    
        print(f"\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"  Plate: {plate_width} x {plate_depth} x {plate_height} mm")
        print(f"  Slot:  {slot_width} x {plate_depth} x {plate_height} mm (through)")
        print(f"  Volume: {actual_vol:.2f} mm³")
        print(f"  Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00996962/gpt_generated.stl')
