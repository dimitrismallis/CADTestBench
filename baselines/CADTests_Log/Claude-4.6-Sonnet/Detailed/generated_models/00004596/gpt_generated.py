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
        height = 1.5          # length of the cylinder (along X axis, horizontal)
        outer_diameter = 0.75
        inner_diameter = 0.3125
        outer_radius = outer_diameter / 2.0   # 0.375
        inner_radius = inner_diameter / 2.0   # 0.15625
    
        # --- Step 1: Create outer cylinder oriented horizontally (axis along X) ---
        # Use YZ plane so extrusion goes along X direction
        outer_cyl = (
            cq.Workplane("YZ")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = outer_cyl.val().BoundingBox()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Outer Cylinder] Expected: x={height:.4f}, y={outer_diameter:.4f}, z={outer_diameter:.4f}")
        vol_outer = math.pi * outer_radius**2 * height
        print(f"[Step 1 - Outer Cylinder] Volume: {outer_cyl.val().Volume():.6f} (expected: {vol_outer:.6f})")
        face_count = outer_cyl.faces().size()
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count} (expected: 3 for a cylinder)")
        cyl_faces = outer_cyl.faces("%Cylinder").size()
        print(f"[Step 1 - Outer Cylinder] Cylindrical faces: {cyl_faces} (expected: 1)")
        pass_check = (
            abs(bb.xlen - height) < 0.01 and
            abs(bb.ylen - outer_diameter) < 0.01 and
            abs(bb.zlen - outer_diameter) < 0.01
        )
        print(f"[Step 1 - Outer Cylinder] {'PASS' if pass_check else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut inner hole along the cylinder axis (X axis) ---
        # The hole runs along X, so we select the face at <X (or >X) and drill through
        # We need to work on a face perpendicular to X and cut through all
        hollow_cyl = (
            outer_cyl
            .faces("<X")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = hollow_cyl.val().BoundingBox()
        print(f"[Step 2 - Hollow Cylinder] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Hollow Cylinder] Expected: x={height:.4f}, y={outer_diameter:.4f}, z={outer_diameter:.4f}")
        vol_hollow = math.pi * (outer_radius**2 - inner_radius**2) * height
        print(f"[Step 2 - Hollow Cylinder] Volume: {hollow_cyl.val().Volume():.6f} (expected: {vol_hollow:.6f})")
        face_count2 = hollow_cyl.faces().size()
        print(f"[Step 2 - Hollow Cylinder] Face count: {face_count2} (expected: 4 for hollow cylinder)")
        cyl_faces2 = hollow_cyl.faces("%Cylinder").size()
        print(f"[Step 2 - Hollow Cylinder] Cylindrical faces: {cyl_faces2} (expected: 2 - inner and outer)")
        pass_check2 = (
            abs(bb2.xlen - height) < 0.01 and
            abs(bb2.ylen - outer_diameter) < 0.01 and
            abs(bb2.zlen - outer_diameter) < 0.01 and
            abs(hollow_cyl.val().Volume() - vol_hollow) / vol_hollow < 0.01
        )
        print(f"[Step 2 - Hollow Cylinder] {'PASS' if pass_check2 else 'MISMATCH: check dimensions or volume'}")
    
        # --- Step 3: Verify orientation is horizontal ---
        # The long axis should be along X: xlen should be the largest dimension
        print(f"[Step 3 - Orientation Check] xlen={bb2.xlen:.4f} (should be largest = {height})")
        print(f"[Step 3 - Orientation Check] ylen={bb2.ylen:.4f}, zlen={bb2.zlen:.4f} (should equal outer_diameter={outer_diameter})")
        is_horizontal = bb2.xlen > bb2.ylen and bb2.xlen > bb2.zlen
        print(f"[Step 3 - Orientation Check] {'PASS - cylinder is horizontal (long axis along X)' if is_horizontal else 'MISMATCH: cylinder may not be horizontal'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = hollow_cyl.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - height) < TOL, \
            f"X length (height/length): expected {height}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - outer_diameter) < TOL, \
            f"Y length (outer diameter): expected {outer_diameter}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - outer_diameter) < TOL, \
            f"Z length (outer diameter): expected {outer_diameter}, got {bb_final.zlen}"
    
        # Horizontal orientation: long axis along X
        assert bb_final.xlen > bb_final.ylen, \
            f"Cylinder should be horizontal: xlen={bb_final.xlen} should be > ylen={bb_final.ylen}"
        assert bb_final.xlen > bb_final.zlen, \
            f"Cylinder should be horizontal: xlen={bb_final.xlen} should be > zlen={bb_final.zlen}"
    
        # Volume check: annular cross-section * height
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol = hollow_cyl.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 4 faces (2 flat annular ends + 1 outer cylindrical + 1 inner cylindrical)
        total_faces = hollow_cyl.faces().size()
        assert total_faces == 4, \
            f"Face count: expected 4 (2 annular ends + 2 cylindrical surfaces), got {total_faces}"
    
        # Cylindrical face count: 2 (inner and outer)
        cyl_face_count = hollow_cyl.faces("%Cylinder").size()
        assert cyl_face_count == 2, \
            f"Cylindrical faces: expected 2 (inner + outer), got {cyl_face_count}"
    
        # Check that a point on the inner hole axis is NOT inside the solid (it's hollow)
        center_point = (bb_final.xmin + height / 2, 0, 0)
        is_hollow = not hollow_cyl.val().isInside(center_point)
        assert is_hollow, \
            f"Center of cylinder should be hollow (empty), but isInside returned True"
    
        # Check that a point on the outer wall IS inside the solid
        mid_x = bb_final.xmin + height / 2
        outer_wall_point = (mid_x, outer_radius * 0.8, 0)
        assert hollow_cyl.val().isInside(outer_wall_point), \
            f"Point on outer wall should be inside solid: {outer_wall_point}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return hollow_cyl
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00004596/gpt_generated.stl')
