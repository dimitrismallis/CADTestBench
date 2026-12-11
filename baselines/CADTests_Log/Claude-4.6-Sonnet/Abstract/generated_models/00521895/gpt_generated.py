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
        box_length = 80.0
        box_width  = 60.0
        box_height = 10.0
    
        cyl_outer_r = 15.0
        cyl_inner_r = 10.0
        cyl_height  = 20.0
    
        # --- Step 1: Create the extruded rectangle (box) ---
        base = cq.Workplane("XY").box(box_length, box_width, box_height)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = box_length * box_width * box_height
        face_count = base.faces().size()
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Box] Expected:    x={box_length:.2f}, y={box_width:.2f}, z={box_height:.2f}")
        print(f"[Step 1 - Base Box] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base Box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Box] {'PASS' if abs(bb.xlen - box_length) < 0.01 and abs(bb.ylen - box_width) < 0.01 and abs(bb.zlen - box_height) < 0.01 else 'MISMATCH: box dimensions wrong'}")
    
        # --- Step 2: Create the outer cylinder (solid) centered on top of the box ---
        # The box top face is at z = box_height/2 = 5.0
        # We place the cylinder so its base starts at z=5 (top of box), extending upward
        outer_cyl = (
            cq.Workplane("XY")
            .workplane(offset=box_height / 2)
            .circle(cyl_outer_r)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = outer_cyl.val().BoundingBox()
        vol2 = outer_cyl.val().Volume()
        expected_vol2 = math.pi * cyl_outer_r**2 * cyl_height
        print(f"\n[Step 2 - Outer Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Outer Cylinder] Expected diameter: {2*cyl_outer_r:.2f}, height: {cyl_height:.2f}")
        print(f"[Step 2 - Outer Cylinder] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Outer Cylinder] Faces: {outer_cyl.faces().size()} (expected: 3 for solid cylinder)")
        print(f"[Step 2 - Outer Cylinder] {'PASS' if abs(bb2.xlen - 2*cyl_outer_r) < 0.01 and abs(bb2.zlen - cyl_height) < 0.01 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 3: Union the box and outer cylinder ---
        combined = base.union(outer_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = combined.val().BoundingBox()
        vol3 = combined.val().Volume()
        expected_vol3 = expected_vol + expected_vol2  # approximate (no overlap since cyl sits on top)
        print(f"\n[Step 3 - Union Box+Cylinder] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union Box+Cylinder] Expected z span: {box_height + cyl_height:.2f}")
        print(f"[Step 3 - Union Box+Cylinder] Volume: {vol3:.2f} (expected ~{expected_vol3:.2f})")
        print(f"[Step 3 - Union Box+Cylinder] {'PASS' if abs(bb3.zlen - (box_height + cyl_height)) < 0.01 else 'MISMATCH: combined height wrong'}")
    
        # --- Step 4: Create the inner cylinder (bore) to hollow out the cylinder ---
        # The bore goes from the top of the box (z=5) through the full cylinder height (z=25)
        # We cut through the entire combined solid from the top
        inner_cyl = (
            cq.Workplane("XY")
            .workplane(offset=box_height / 2)
            .circle(cyl_inner_r)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 4 ---
        bb4 = inner_cyl.val().BoundingBox()
        vol4 = inner_cyl.val().Volume()
        expected_vol4 = math.pi * cyl_inner_r**2 * cyl_height
        print(f"\n[Step 4 - Inner Cylinder (bore)] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Inner Cylinder (bore)] Volume: {vol4:.2f} (expected: {expected_vol4:.2f})")
        print(f"[Step 4 - Inner Cylinder (bore)] {'PASS' if abs(bb4.xlen - 2*cyl_inner_r) < 0.01 and abs(bb4.zlen - cyl_height) < 0.01 else 'MISMATCH: bore dimensions wrong'}")
    
        # --- Step 5: Cut the inner cylinder from the combined solid ---
        result = combined.cut(inner_cyl)
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        vol5 = result.val().Volume()
        expected_vol5 = expected_vol3 - expected_vol4
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 5 - Final (Hollow Cylinder)] BoundingBox: x={bb5.xlen:.2f}, y={bb5.ylen:.2f}, z={bb5.zlen:.2f}")
        print(f"[Step 5 - Final (Hollow Cylinder)] Volume: {vol5:.2f} (expected ~{expected_vol5:.2f})")
        print(f"[Step 5 - Final (Hollow Cylinder)] Cylindrical faces: {cyl_faces} (expected: 2 — inner and outer)")
        print(f"[Step 5 - Final (Hollow Cylinder)] Total faces: {result.faces().size()}")
        print(f"[Step 5 - Final (Hollow Cylinder)] {'PASS' if abs(vol5 - expected_vol5) / expected_vol5 < 0.01 else 'MISMATCH: volume after cut wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - box_length) < TOL, \
            f"X length: expected {box_length}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - box_width) < TOL, \
            f"Y length: expected {box_width}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - (box_height + cyl_height)) < TOL, \
            f"Z length: expected {box_height + cyl_height}, got {bb_final.zlen:.4f}"
    
        # Z extents: bottom at -box_height/2, top at box_height/2 + cyl_height
        assert abs(bb_final.zmin - (-box_height / 2)) < TOL, \
            f"Z min: expected {-box_height/2}, got {bb_final.zmin:.4f}"
        assert abs(bb_final.zmax - (box_height / 2 + cyl_height)) < TOL, \
            f"Z max: expected {box_height/2 + cyl_height}, got {bb_final.zmax:.4f}"
    
        # Volume check: box + hollow cylinder annulus
        vol_box = box_length * box_width * box_height
        vol_annulus = math.pi * (cyl_outer_r**2 - cyl_inner_r**2) * cyl_height
        expected_total_vol = vol_box + vol_annulus
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.02, \
            f"Volume: expected ~{expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical faces: 2 (inner wall + outer wall of hollow cylinder)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, \
            f"Cylindrical faces: expected 2, got {cyl_face_count}"
    
        # The solid should be centered in X and Y (symmetric)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X should be ~0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"Center Y should be ~0, got {center.y:.4f}"
    
        # Point inside the hollow (bore) should NOT be inside the solid
        bore_point = (0, 0, box_height / 2 + cyl_height / 2)  # center of bore
        assert not result.val().isInside(bore_point), \
            f"Point {bore_point} should be inside the hollow bore, not the solid"
    
        # Point inside the box should be inside the solid
        box_point = (0, 0, 0)
        assert result.val().isInside(box_point), \
            f"Point {box_point} should be inside the solid box"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00521895/gpt_generated.stl')
