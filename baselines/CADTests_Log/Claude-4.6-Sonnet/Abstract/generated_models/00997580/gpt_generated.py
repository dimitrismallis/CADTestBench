import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_length = 80.0   # X dimension of base rectangle
        base_width  = 60.0   # Y dimension of base rectangle
        base_height = 10.0   # Z extrusion of base rectangle
    
        slot_length = 40.0   # X dimension of slot (~half of base_length)
        slot_width  = 30.0   # Y dimension of slot (~half of base_width)
        slot_depth  =  6.0   # depth of slot (less than base_height)
    
        # --- Step 1: Create base rectangle and extrude ---
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_length * base_width * base_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base box] Expected:    x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 1 - Base box] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - base_length) < 0.01 and abs(bb.ylen - base_width) < 0.01 and abs(bb.zlen - base_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base box] Volume check: {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Create slot by negatively extruding a smaller rectangle ---
        # Select the top face, place a workplane, draw the smaller rectangle,
        # then cut downward by slot_depth (cutBlind uses negative for downward cut)
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(slot_length, slot_width)
            .cutBlind(-slot_depth)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        slot_vol = slot_length * slot_width * slot_depth
        expected_vol2 = expected_vol - slot_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Slot cut] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Slot cut] Expected:    x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 2 - Slot cut] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Slot cut] Total faces: {face_count2}")
        print(f"[Step 2 - Slot cut] Planar faces: {planar_faces}")
        print(f"[Step 2 - Slot cut] Cylindrical faces: {cyl_faces} (expected: 0 — all flat)")
        # A box with a rectangular slot should have:
        # 6 original faces - 1 top face + 1 slot bottom + 4 slot walls + 1 top face (with hole) = 11 faces
        # Actually: 5 outer faces (bottom + 4 sides) + 1 top (with slot opening) + 4 slot walls + 1 slot floor = 11
        print(f"[Step 2 - Slot cut] Face count check: {'PASS' if face_count2 == 11 else f'MISMATCH: expected 11, got {face_count2}'}")
        print(f"[Step 2 - Slot cut] BBox unchanged: {'PASS' if abs(bb2.xlen - base_length) < 0.01 and abs(bb2.ylen - base_width) < 0.01 and abs(bb2.zlen - base_height) < 0.01 else 'MISMATCH: bounding box changed'}")
        print(f"[Step 2 - Slot cut] Volume check: {'PASS' if abs(vol2 - expected_vol2) < 0.1 else f'MISMATCH: expected {expected_vol2:.2f}, got {vol2:.2f}'}")
    
        # --- Debug: Slot geometry verification ---
        # Check that the slot floor is at the correct Z height
        floor_z = base_height - slot_depth  # = 4.0
        # The slot floor face should be at z = floor_z
        # Find faces at that Z level
        all_faces = result.faces().vals()
        floor_faces = [f for f in all_faces if abs(f.Center().z - floor_z) < 0.1]
        print(f"\n[Step 2 - Slot floor] Expected floor Z: {floor_z:.2f}")
        print(f"[Step 2 - Slot floor] Faces near floor Z: {len(floor_faces)} (expected: 1)")
        if floor_faces:
            floor_area = floor_faces[0].Area()
            expected_floor_area = slot_length * slot_width
            print(f"[Step 2 - Slot floor] Floor area: {floor_area:.2f} (expected: {expected_floor_area:.2f})")
            print(f"[Step 2 - Slot floor] Floor area check: {'PASS' if abs(floor_area - expected_floor_area) < 0.1 else 'MISMATCH: floor area wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_FRAC = 0.001  # 0.1% tolerance on volume
    
        # 1. Overall bounding box must match the base rectangle dimensions
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - base_length) < TOL, \
            f"Final X: expected {base_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - base_width) < TOL, \
            f"Final Y: expected {base_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - base_height) < TOL, \
            f"Final Z: expected {base_height}, got {bb_final.zlen}"
    
        # 2. Volume = base volume minus slot volume
        vol_final = result.val().Volume()
        slot_vol_expected = slot_length * slot_width * slot_depth
        base_vol_expected = base_length * base_width * base_height
        expected_final_vol = base_vol_expected - slot_vol_expected
        assert abs(vol_final - expected_final_vol) / expected_final_vol < VOL_TOL_FRAC, \
            f"Volume: expected {expected_final_vol:.2f}, got {vol_final:.2f}"
    
        # 3. No cylindrical faces (all cuts are rectangular)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # 4. Face count: 11 planar faces for a box with one rectangular slot
        assert result.faces().size() == 11, \
            f"Total faces: expected 11, got {result.faces().size()}"
    
        # 5. Slot floor exists at correct Z height
        floor_z_expected = base_height - slot_depth  # 4.0 mm
        all_faces_final = result.faces().vals()
        floor_faces_final = [f for f in all_faces_final if abs(f.Center().z - floor_z_expected) < 0.1]
        assert len(floor_faces_final) == 1, \
            f"Slot floor faces at z={floor_z_expected}: expected 1, got {len(floor_faces_final)}"
    
        # 6. Slot floor area matches slot dimensions
        floor_area_final = floor_faces_final[0].Area()
        expected_floor_area_final = slot_length * slot_width
        assert abs(floor_area_final - expected_floor_area_final) < 0.1, \
            f"Slot floor area: expected {expected_floor_area_final:.2f}, got {floor_area_final:.2f}"
    
        # 7. Slot is centered: center of mass of the solid should be at x=0, y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        # 8. Slot does NOT go all the way through (floor exists above z=0)
        assert floor_z_expected > 0, \
            f"Slot floor Z ({floor_z_expected}) must be above 0 (slot must not be through-hole)"
    
        # 9. Point inside the slot (above floor, below top) should be outside the solid
        slot_interior_point = (0, 0, base_height - slot_depth / 2)  # midpoint of slot depth
        assert not result.val().isInside(slot_interior_point), \
            f"Point {slot_interior_point} should be outside solid (inside slot void)"
    
        # 10. Point below the slot floor should be inside the solid
        below_floor_point = (0, 0, floor_z_expected / 2)  # midpoint between bottom and floor
        assert result.val().isInside(below_floor_point), \
            f"Point {below_floor_point} should be inside solid (below slot floor)"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997580/gpt_generated.stl')
