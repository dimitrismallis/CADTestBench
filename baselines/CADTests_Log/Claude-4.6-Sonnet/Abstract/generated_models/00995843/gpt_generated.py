import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_radius = 20.0
        base_height = 30.0
        top_radius = base_radius / 2.0   # half the radius = 10.0
        top_height = 15.0                # smaller than base height (30)
    
        # --- Step 1: Create base cylinder ---
        # Draw a circle on XY plane and extrude upward
        result = cq.Workplane("XY").circle(base_radius).extrude(base_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_base = math.pi * base_radius**2 * base_height
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={2*base_radius:.2f}, y={2*base_radius:.2f}, z={base_height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.4f}, Expected: {expected_vol_base:.4f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Base Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Base Cylinder] BBox PASS" if (
            abs(bb.xlen - 2*base_radius) < 0.01 and
            abs(bb.ylen - 2*base_radius) < 0.01 and
            abs(bb.zlen - base_height) < 0.01
        ) else "[Step 1 - Base Cylinder] BBox MISMATCH")
        print(f"[Step 1 - Base Cylinder] Volume PASS" if abs(vol - expected_vol_base) < 0.1
              else f"[Step 1 - Base Cylinder] Volume MISMATCH")
    
        # --- Step 2: Add top (smaller) cylinder on top of base ---
        # Select the top face of the base cylinder, create a workplane,
        # draw a circle of half the radius, and extrude upward
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(top_radius)
            .extrude(top_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol_top = math.pi * top_radius**2 * top_height
        expected_vol_total = expected_vol_base + expected_vol_top
        face_count2 = result.faces().size()
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Top Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Top Cylinder] Expected BBox: x={2*base_radius:.2f}, y={2*base_radius:.2f}, z={base_height+top_height:.2f}")
        print(f"[Step 2 - Top Cylinder] Volume: {vol2:.4f}, Expected: {expected_vol_total:.4f}")
        print(f"[Step 2 - Top Cylinder] Face count: {face_count2} (expected 5: base bottom, base side, annular ring, top side, top cap)")
        print(f"[Step 2 - Top Cylinder] Cylindrical faces: {cyl_faces2} (expected 2: base side + top side)")
        print(f"[Step 2 - Top Cylinder] BBox PASS" if (
            abs(bb2.xlen - 2*base_radius) < 0.01 and
            abs(bb2.ylen - 2*base_radius) < 0.01 and
            abs(bb2.zlen - (base_height + top_height)) < 0.01
        ) else "[Step 2 - Top Cylinder] BBox MISMATCH")
        print(f"[Step 2 - Top Cylinder] Volume PASS" if abs(vol2 - expected_vol_total) < 0.5
              else f"[Step 2 - Top Cylinder] Volume MISMATCH")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_REL = 0.001  # 0.1% relative tolerance
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - 2*base_radius) < TOL, \
            f"Final BBox X: expected {2*base_radius}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - 2*base_radius) < TOL, \
            f"Final BBox Y: expected {2*base_radius}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - (base_height + top_height)) < TOL, \
            f"Final BBox Z: expected {base_height + top_height}, got {bb_final.zlen}"
    
        # Z extents: base starts at 0, top ends at base_height + top_height
        assert abs(bb_final.zmin) < TOL, \
            f"Final zmin: expected 0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - (base_height + top_height)) < TOL, \
            f"Final zmax: expected {base_height + top_height}, got {bb_final.zmax}"
    
        # Volume check
        vol_final = result.val().Volume()
        expected_vol_final = math.pi * base_radius**2 * base_height + math.pi * top_radius**2 * top_height
        assert abs(vol_final - expected_vol_final) / expected_vol_final < VOL_TOL_REL, \
            f"Final Volume: expected {expected_vol_final:.4f}, got {vol_final:.4f}"
    
        # Face count: bottom flat + base cylinder side + annular ring (step) + top cylinder side + top flat = 5
        face_count_final = result.faces().size()
        assert face_count_final == 5, \
            f"Final face count: expected 5, got {face_count_final}"
    
        # Cylindrical faces: 2 (base side + top side)
        cyl_face_count_final = result.faces("%Cylinder").size()
        assert cyl_face_count_final == 2, \
            f"Final cylindrical face count: expected 2, got {cyl_face_count_final}"
    
        # Top radius check: top cylinder should be half the base radius
        assert abs(top_radius - base_radius / 2.0) < TOL, \
            f"Top radius: expected {base_radius/2.0}, got {top_radius}"
    
        # Top height should be smaller than base height
        assert top_height < base_height, \
            f"Top height {top_height} should be less than base height {base_height}"
    
        # Containment check: a point inside the base cylinder (not in top) should be inside
        base_interior_point = (0, 0, base_height / 2.0)
        assert result.val().isInside(base_interior_point), \
            f"Point {base_interior_point} should be inside the base cylinder"
    
        # Containment check: a point inside the top cylinder should be inside
        top_interior_point = (0, 0, base_height + top_height / 2.0)
        assert result.val().isInside(top_interior_point), \
            f"Point {top_interior_point} should be inside the top cylinder"
    
        # A point outside the top cylinder radius but at top cylinder height should be outside
        outside_top_point = (top_radius + 5.0, 0, base_height + top_height / 2.0)
        assert not result.val().isInside(outside_top_point), \
            f"Point {outside_top_point} should be outside the top cylinder"
    
        # Center of mass should be on the Z axis (x=0, y=0) due to symmetry
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] Base cylinder: r={base_radius}, h={base_height}")
        print(f"[Final Verification] Top cylinder:  r={top_radius}, h={top_height}")
        print(f"[Final Verification] Total volume: {vol_final:.4f} (expected {expected_vol_final:.4f})")
        print(f"[Final Verification] Total height: {bb_final.zlen:.2f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00995843/gpt_generated.stl')
