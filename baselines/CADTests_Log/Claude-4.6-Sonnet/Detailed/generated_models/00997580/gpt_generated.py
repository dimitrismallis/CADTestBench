import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Base rectangular box ---
        # length=1.125, width=1.5, height=0.06, centered at origin
        base_length = 1.125
        base_width  = 1.5
        base_height = 0.06
    
        result = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_length * base_width * base_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base Box] Expected:    x={base_length}, y={base_width}, z={base_height}")
        print(f"[Step 1 - Base Box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base Box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Box] BBox X: {'PASS' if abs(bb.xlen - base_length) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] BBox Y: {'PASS' if abs(bb.ylen - base_width)  < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] BBox Z: {'PASS' if abs(bb.zlen - base_height) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Volume: {'PASS' if abs(vol - expected_vol) < 1e-6 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Faces:  {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Slot on top face ---
        # Slot: length=0.3825, width=0.7575, depth=0.03, centered on top face
        slot_length = 0.3825
        slot_width  = 0.7575
        slot_depth  = 0.03
    
        # Box is centered at origin:
        #   top face at z = +base_height/2 = +0.03
        #   bottom face at z = -base_height/2 = -0.03
        # Slot opens at top (z=+0.03) and goes down to:
        #   slot_floor_z = base_height/2 - slot_depth = 0.03 - 0.03 = 0.0
        # Slot cutter box center z = top_z - slot_depth/2 = 0.03 - 0.015 = +0.015
        top_z = base_height / 2.0          # +0.03
        slot_floor_z = top_z - slot_depth  # 0.03 - 0.03 = 0.0
        slot_cutter_z_center = top_z - slot_depth / 2.0  # 0.03 - 0.015 = +0.015
    
        slot_cutter = (
            cq.Workplane("XY")
            .box(slot_length, slot_width, slot_depth, centered=True)
            .translate((0, 0, slot_cutter_z_center))
        )
    
        result = result.cut(slot_cutter)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        slot_vol = slot_length * slot_width * slot_depth
        expected_vol2 = expected_vol - slot_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Slot Cut] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Slot Cut] Expected BBox unchanged: x={base_length}, y={base_width}, z={base_height}")
        print(f"[Step 2 - Slot Cut] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - Slot Cut] Total Faces: {face_count2}")
        print(f"[Step 2 - Slot Cut] Planar Faces: {plane_faces}, Cylindrical Faces: {cyl_faces}")
        print(f"[Step 2 - Slot Cut] BBox X: {'PASS' if abs(bb2.xlen - base_length) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Slot Cut] BBox Y: {'PASS' if abs(bb2.ylen - base_width)  < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Slot Cut] BBox Z: {'PASS' if abs(bb2.zlen - base_height) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Slot Cut] Volume: {'PASS' if abs(vol2 - expected_vol2) < 1e-6 else 'MISMATCH'}")
        print(f"[Step 2 - Slot Cut] Faces:  {'PASS' if face_count2 == 11 else f'NOTE: got {face_count2} (expected ~11)'}")
    
        # Print key Z coordinates for verification
        print(f"\n[Step 2 - Geometry] top_z={top_z:.4f}, slot_floor_z={slot_floor_z:.4f}")
        print(f"[Step 2 - Geometry] bottom_z={-base_height/2.0:.4f}")
        print(f"[Step 2 - Geometry] slot cavity: z in [{slot_floor_z:.4f}, {top_z:.4f}]")
        print(f"[Step 2 - Geometry] solid below slot: z in [{-base_height/2.0:.4f}, {slot_floor_z:.4f}]")
    
        # --- Final object verification ---
        TOL = 1e-4
        VOL_TOL_REL = 0.001  # 0.1% relative tolerance
    
        solid_shape = result.val()
        bb_final = solid_shape.BoundingBox()
    
        # Bounding box should still match the base box (slot doesn't change outer dims)
        assert abs(bb_final.xlen - base_length) < TOL, \
            f"Final BBox X: expected {base_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - base_width) < TOL, \
            f"Final BBox Y: expected {base_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - base_height) < TOL, \
            f"Final BBox Z: expected {base_height}, got {bb_final.zlen}"
    
        # Volume: base minus slot
        final_vol = solid_shape.Volume()
        expected_final_vol = base_length * base_width * base_height - slot_length * slot_width * slot_depth
        assert abs(final_vol - expected_final_vol) / expected_final_vol < VOL_TOL_REL, \
            f"Final Volume: expected ~{expected_final_vol:.6f}, got {final_vol:.6f}"
    
        # No cylindrical faces (all cuts are rectangular)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Face count: 6 (base box) - 1 (original top) + 1 (top with hole) + 4 (slot walls) + 1 (slot floor) = 11
        assert result.faces().size() == 11, \
            f"Face count: expected 11, got {result.faces().size()}"
    
        # --- Slot geometry verification using isInside ---
        # Box centered at origin:
        #   top_z    = +0.03  (top face of base)
        #   bottom_z = -0.03  (bottom face of base)
        #   slot_floor_z = 0.0  (floor of slot, since slot_depth == base_height/2)
        bottom_z = -base_height / 2.0  # -0.03
    
        # 1. Point inside slot cavity (between floor and top opening) → outside solid (air)
        slot_cavity_z = slot_floor_z + slot_depth / 2.0  # midpoint of slot = +0.015
        assert not solid_shape.isInside((0, 0, slot_cavity_z)), \
            f"Center of slot cavity at z={slot_cavity_z} should be outside solid (air)"
    
        # 2. Point just below slot floor (inside solid material) → inside solid
        point_below_floor = (0, 0, slot_floor_z - 0.005)  # z = -0.005, inside solid
        assert solid_shape.isInside(point_below_floor), \
            f"Point just below slot floor at z={slot_floor_z - 0.005} should be inside solid"
    
        # 3. Point at bottom of solid → inside solid
        point_bottom_interior = (0, 0, bottom_z + 0.005)  # z = -0.025, inside solid
        assert solid_shape.isInside(point_bottom_interior), \
            f"Point near bottom of solid at z={bottom_z + 0.005} should be inside solid"
    
        # 4. Slot is centered: all four corners of slot cavity should be outside solid (air)
        slot_inner_x = slot_length / 2.0 - 0.01   # just inside slot X boundary
        slot_inner_y = slot_width  / 2.0 - 0.01   # just inside slot Y boundary
        for sx, sy in [(1,1), (1,-1), (-1,1), (-1,-1)]:
            pt = (sx * slot_inner_x, sy * slot_inner_y, slot_cavity_z)
            assert not solid_shape.isInside(pt), \
                f"Slot corner ({sx},{sy}) at {pt} should be outside solid (in slot cavity)"
    
        # 5. Points outside slot footprint at same Z should be inside solid
        outside_slot_x = slot_length / 2.0 + 0.05   # well outside slot in X
        outside_slot_y = slot_width  / 2.0 + 0.05   # well outside slot in Y
        assert solid_shape.isInside((outside_slot_x, 0, slot_cavity_z)), \
            f"Point outside slot footprint (+X) at z={slot_cavity_z} should be inside solid"
        assert solid_shape.isInside((0, outside_slot_y, slot_cavity_z)), \
            f"Point outside slot footprint (+Y) at z={slot_cavity_z} should be inside solid"
    
        # 6. Slot does NOT go all the way through (slot_depth=0.03 < base_height=0.06)
        # Bottom face should be solid (no hole)
        assert solid_shape.isInside((0, 0, bottom_z + 0.001)), \
            f"Point just above bottom face should be inside solid (slot doesn't go through)"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997580/gpt_generated.stl')
