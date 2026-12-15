import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_length = 80.0
        base_width  = 60.0
        base_height = 10.0
    
        tier2_length = 60.0
        tier2_width  = 40.0
        tier2_height = 10.0
    
        # --- Step 1: Base rectangle extruded ---
        # Draw a rectangle on XY plane centered at origin, extrude upward
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = base_length * base_width * base_height
        face_count1 = result.faces().size()
        print(f"[Step 1 - Base] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base] Expected:    x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 1 - Base] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Base] Faces: {face_count1} (expected: 6 for a box)")
        print(f"[Step 1 - Base] BBox PASS" if (
            abs(bb1.xlen - base_length) < 0.01 and
            abs(bb1.ylen - base_width)  < 0.01 and
            abs(bb1.zlen - base_height) < 0.01
        ) else "[Step 1 - Base] BBox MISMATCH")
        print(f"[Step 1 - Base] Volume PASS" if abs(vol1 - expected_vol1) < 0.1 else "[Step 1 - Base] Volume MISMATCH")
        print(f"[Step 1 - Base] Faces PASS" if face_count1 == 6 else "[Step 1 - Base] Faces MISMATCH")
    
        # --- Step 2: Second tier (smaller rectangle) on top of base ---
        # Select the top face of the base, create a workplane there,
        # draw a smaller centered rectangle, and extrude upward
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(tier2_length, tier2_width)
            .extrude(tier2_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (base_length * base_width * base_height) + (tier2_length * tier2_width * tier2_height)
        face_count2 = result.faces().size()
        total_height = base_height + tier2_height
    
        print(f"\n[Step 2 - Tier2] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Tier2] Expected:    x={base_length:.2f}, y={base_width:.2f}, z={total_height:.2f}")
        print(f"[Step 2 - Tier2] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Tier2] Faces: {face_count2}")
        # A tiered box: base has 6 faces, tier2 adds 4 side faces + 1 top face,
        # but the bottom of tier2 is shared with top of base (partially covered),
        # so the top of base is split into a frame region + the tier2 footprint area.
        # Expected faces: base bottom(1) + base 4 sides(4) + base top annular ring(1 or split)
        #                 + tier2 4 sides(4) + tier2 top(1) = varies by OCCT topology
        print(f"[Step 2 - Tier2] BBox PASS" if (
            abs(bb2.xlen - base_length) < 0.01 and
            abs(bb2.ylen - base_width)  < 0.01 and
            abs(bb2.zlen - total_height) < 0.01
        ) else "[Step 2 - Tier2] BBox MISMATCH")
        print(f"[Step 2 - Tier2] Volume PASS" if abs(vol2 - expected_vol2) < 0.5 else "[Step 2 - Tier2] Volume MISMATCH")
    
        # --- Debug: Inspect top and bottom faces ---
        top_faces = result.faces(">Z")
        bottom_faces = result.faces("<Z")
        print(f"\n[Step 2 - Tier2] Top face count (>Z): {top_faces.size()}")
        print(f"[Step 2 - Tier2] Bottom face count (<Z): {bottom_faces.size()}")
    
        # Check center of mass is at x=0, y=0 (symmetric)
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Tier2] Center of mass: x={com.x:.4f}, y={com.y:.4f}, z={com.z:.4f}")
        print(f"[Step 2 - Tier2] CoM symmetry PASS" if (
            abs(com.x) < 0.01 and abs(com.y) < 0.01
        ) else "[Step 2 - Tier2] CoM symmetry MISMATCH")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_FRAC = 0.001  # 0.1% tolerance on volume
    
        # 1. Overall bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base_length) < TOL, \
            f"Overall X: expected {base_length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - base_width) < TOL, \
            f"Overall Y: expected {base_width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - (base_height + tier2_height)) < TOL, \
            f"Overall Z: expected {base_height + tier2_height}, got {bb.zlen:.4f}"
    
        # 2. Volume: sum of both tiers
        expected_total_vol = (base_length * base_width * base_height) + \
                             (tier2_length * tier2_width * tier2_height)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < VOL_TOL_FRAC, \
            f"Volume: expected {expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # 3. The object has exactly one solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # 4. Top face is at z = base_height + tier2_height
        top_bb = result.faces(">Z").val().BoundingBox()
        assert abs(top_bb.zmax - (base_height + tier2_height)) < TOL, \
            f"Top face Z: expected {base_height + tier2_height}, got {top_bb.zmax:.4f}"
    
        # 5. Bottom face is at z = 0 (or -base_height/2 if centered — check actual)
        bot_bb = result.faces("<Z").val().BoundingBox()
        assert abs(bot_bb.zmin - bb.zmin) < TOL, \
            f"Bottom face Z: expected {bb.zmin:.4f}, got {bot_bb.zmin:.4f}"
    
        # 6. Top face dimensions match tier2 (smaller rectangle)
        top_face_bb = result.faces(">Z").val().BoundingBox()
        assert abs(top_face_bb.xlen - tier2_length) < TOL, \
            f"Top face X (tier2 length): expected {tier2_length}, got {top_face_bb.xlen:.4f}"
        assert abs(top_face_bb.ylen - tier2_width) < TOL, \
            f"Top face Y (tier2 width): expected {tier2_width}, got {top_face_bb.ylen:.4f}"
    
        # 7. Bottom face dimensions match base rectangle
        bot_face_bb = result.faces("<Z").val().BoundingBox()
        assert abs(bot_face_bb.xlen - base_length) < TOL, \
            f"Bottom face X (base length): expected {base_length}, got {bot_face_bb.xlen:.4f}"
        assert abs(bot_face_bb.ylen - base_width) < TOL, \
            f"Bottom face Y (base width): expected {base_width}, got {bot_face_bb.ylen:.4f}"
    
        # 8. Center of mass is symmetric about X=0 and Y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X not centered: got {com.x:.4f}"
        assert abs(com.y) < TOL, f"CoM Y not centered: got {com.y:.4f}"
    
        # 9. CoM Z is between 0 and total height (weighted average of two tiers)
        vol_base = base_length * base_width * base_height
        vol_tier2 = tier2_length * tier2_width * tier2_height
        # base CoM z = base_height/2 (relative to bottom), tier2 CoM z = base_height + tier2_height/2
        # But box is centered on XY, so z starts at 0 (centered=True means z from -h/2 to h/2 for box)
        # Actually with extrude from XY plane, z goes from 0 to base_height for base
        expected_com_z = (vol_base * (base_height / 2.0) + vol_tier2 * (base_height + tier2_height / 2.0)) / (vol_base + vol_tier2)
        assert abs(com.z - expected_com_z) < 0.1, \
            f"CoM Z: expected ~{expected_com_z:.4f}, got {com.z:.4f}"
    
        # 10. A point inside the base (but outside tier2 footprint) should be inside the solid
        # e.g., at x=35 (near edge of base, outside tier2 which only goes to x=30)
        test_point_inside_base = (35.0, 0.0, 5.0)  # inside base, outside tier2 footprint
        assert result.val().isInside(test_point_inside_base), \
            f"Point {test_point_inside_base} should be inside the base tier"
    
        # 11. A point inside tier2 should be inside the solid
        test_point_inside_tier2 = (0.0, 0.0, 15.0)  # inside tier2
        assert result.val().isInside(test_point_inside_tier2), \
            f"Point {test_point_inside_tier2} should be inside tier2"
    
        # 12. A point outside both tiers should NOT be inside the solid
        test_point_outside = (39.0, 29.0, 15.0)  # outside tier2 at tier2 height
        assert not result.val().isInside(test_point_outside), \
            f"Point {test_point_outside} should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997852/gpt_generated.stl')
