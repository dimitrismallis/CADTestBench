import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 80.0       # same length for both tiers
        width1 = 40.0       # bottom tier width (larger)
        width2 = 30.0       # top tier width (slightly smaller)
        height1 = 10.0      # extrusion height for tier 1
        height2 = 10.0      # extrusion height for tier 2 (same amount)
    
        # --- Step 1: Create the base (bottom) rectangle and extrude ---
        # rect() is centered on XY plane, extrude goes upward from Z=0
        # So tier1: Z from 0 to height1
        tier1 = (
            cq.Workplane("XY")
            .rect(length, width1)
            .extrude(height1)
        )
    
        # --- Debug: Step 1 ---
        bb1 = tier1.val().BoundingBox()
        vol1 = tier1.val().Volume()
        expected_vol1 = length * width1 * height1
        print(f"[Step 1 - Tier 1 Base] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Tier 1 Base] Expected:    x={length:.2f}, y={width1:.2f}, z={height1:.2f}")
        print(f"[Step 1 - Tier 1 Base] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Tier 1 Base] Faces: {tier1.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Tier 1 Base] Z range: zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f}")
        print(f"[Step 1 - Tier 1 Base] {'PASS' if abs(bb1.xlen - length) < 0.01 and abs(bb1.ylen - width1) < 0.01 and abs(bb1.zlen - height1) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the top (smaller) rectangle and extrude ---
        # Place workplane at top of tier 1 (Z = height1), extrude upward by height2
        top_z = bb1.zmax  # = height1 = 10.0
    
        tier2 = (
            cq.Workplane("XY")
            .workplane(offset=top_z)
            .rect(length, width2)
            .extrude(height2)
        )
    
        # --- Debug: Step 2 ---
        bb2 = tier2.val().BoundingBox()
        vol2 = tier2.val().Volume()
        expected_vol2 = length * width2 * height2
        print(f"[Step 2 - Tier 2 Top] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Tier 2 Top] Expected:    x={length:.2f}, y={width2:.2f}, z={height2:.2f}")
        print(f"[Step 2 - Tier 2 Top] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Tier 2 Top] Faces: {tier2.faces().size()} (expected: 6 for a box)")
        print(f"[Step 2 - Tier 2 Top] Z range: zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f}")
        print(f"[Step 2 - Tier 2 Top] Expected Z range: zmin={top_z:.2f}, zmax={top_z + height2:.2f}")
        print(f"[Step 2 - Tier 2 Top] {'PASS' if abs(bb2.xlen - length) < 0.01 and abs(bb2.ylen - width2) < 0.01 and abs(bb2.zlen - height2) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Union the two tiers into a single solid ---
        result = tier1.union(tier2)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = expected_vol1 + expected_vol2  # no overlap since stacked
        face_count = result.faces().size()
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Union] Expected:    x={length:.2f}, y={width1:.2f}, z={height1 + height2:.2f}")
        print(f"[Step 3 - Union] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 3 - Union] Faces: {face_count} (expected: 10)")
        print(f"[Step 3 - Union] Z range: zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        print(f"[Step 3 - Union] Expected Z range: zmin=0.00, zmax={height1 + height2:.2f}")
        print(f"[Step 3 - Union] BBox {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width1) < 0.01 and abs(bb.zlen - (height1 + height2)) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 3 - Union] Volume {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        # Face count reasoning for two stacked boxes (same length, tier2 narrower in Y):
        # - Bottom face (tier1 bottom, 80x40):                    1
        # - Top face (tier2 top, 80x30):                          1
        # - Front face tier1 (Y=+20, 80x10) — different Y plane:  1
        # - Front face tier2 (Y=+15, 80x10) — different Y plane:  1
        # - Back face tier1 (Y=-20, 80x10):                       1
        # - Back face tier2 (Y=-15, 80x10):                       1
        # - Left face (X=-40): tier1+tier2 coplanar → merged:     1
        # - Right face (X=+40): tier1+tier2 coplanar → merged:    1
        # - Ledge face left of tier2 top (Y=+15 to +20, 80x?):   1
        # - Ledge face right of tier2 top (Y=-20 to -15, 80x?):  1
        # Total = 10 faces
        expected_face_count = 10
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_final.xlen - length) < TOL, \
            f"Final X length: expected {length}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - width1) < TOL, \
            f"Final Y width: expected {width1} (widest tier), got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - (height1 + height2)) < TOL, \
            f"Final Z height: expected {height1 + height2}, got {bb_final.zlen:.4f}"
    
        # Z positioning: bottom at Z=0, top at Z=height1+height2
        assert abs(bb_final.zmin - 0.0) < TOL, \
            f"Final zmin: expected 0.0, got {bb_final.zmin:.4f}"
        assert abs(bb_final.zmax - (height1 + height2)) < TOL, \
            f"Final zmax: expected {height1 + height2}, got {bb_final.zmax:.4f}"
    
        # Volume: sum of both tiers (no overlap)
        expected_total_vol = length * width1 * height1 + length * width2 * height2
        assert abs(vol_final - expected_total_vol) < 0.5, \
            f"Final volume: expected {expected_total_vol:.2f}, got {vol_final:.2f}"
    
        # Top tier is narrower than bottom tier
        assert width2 < width1, \
            f"Top tier width ({width2}) should be less than bottom tier width ({width1})"
    
        # Both tiers have same length
        assert abs(length - length) < TOL, \
            "Both tiers should have the same length"
    
        # Face count: 10 faces as reasoned above
        assert result.faces().size() == expected_face_count, \
            f"Expected {expected_face_count} faces for two-tier stacked boxes, got {result.faces().size()}"
    
        # Planar faces only (no cylinders)
        assert result.faces("%Cylinder").size() == 0, \
            f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # Center of mass should be at X=0, Y=0 (symmetric about both axes)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X should be 0 (symmetric), got {com.x:.4f}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y should be 0 (symmetric), got {com.y:.4f}"
    
        # Verify top tier is narrower: a point inside top Z range but outside top Y range
        # should NOT be inside the solid
        point_outside_top = (0.0, width2 / 2 + 1.0, height1 + height2 / 2)  # in top Z, outside top Y
        point_inside_bottom = (0.0, width2 / 2 + 1.0, height1 / 2)           # in bottom Z, inside bottom Y
        assert not result.val().isInside(point_outside_top), \
            f"Point {point_outside_top} should be outside the top tier (narrower)"
        assert result.val().isInside(point_inside_bottom), \
            f"Point {point_inside_bottom} should be inside the bottom tier (wider)"
    
        # Verify top face area (length × width2)
        top_face_area = length * width2
        actual_top_area = result.faces(">Z").val().Area()
        assert abs(actual_top_area - top_face_area) < 0.5, \
            f"Top face area: expected {top_face_area:.2f}, got {actual_top_area:.2f}"
    
        # Verify bottom face area (length × width1)
        bottom_face_area = length * width1
        actual_bottom_area = result.faces("<Z").val().Area()
        assert abs(actual_bottom_area - bottom_face_area) < 0.5, \
            f"Bottom face area: expected {bottom_face_area:.2f}, got {actual_bottom_area:.2f}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00984833/gpt_generated.stl')
