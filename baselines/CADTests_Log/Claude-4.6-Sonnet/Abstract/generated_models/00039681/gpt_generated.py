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
        # Small hole (first half): inner_d_small = 8mm, outer_d = 20mm
        # Large hole (second half): inner_d_large = 12mm, outer_d = 20mm
        # Ratio: 8/12 = 2/3 ✓
        # Each half length: 20mm
        outer_d       = 20.0
        inner_d_small = 8.0    # smaller hole diameter
        inner_d_large = 12.0   # larger hole diameter (= 3/2 * small)
        half_len      = 20.0
    
        outer_r       = outer_d / 2
        inner_r_small = inner_d_small / 2
        inner_r_large = inner_d_large / 2
    
        # --- Step 1: First half — annular cross-section with small hole, extruded 20mm ---
        first_half = (
            cq.Workplane("XY")
            .circle(outer_r)          # outer circle
            .circle(inner_r_small)    # inner circle (hole) — creates a cutout in the profile
            .extrude(half_len)
        )
    
        # --- Debug: Step 1 ---
        bb1 = first_half.val().BoundingBox()
        vol1 = first_half.val().Volume()
        expected_vol1 = math.pi * (outer_r**2 - inner_r_small**2) * half_len
        face_count1 = first_half.faces().size()
        cyl_faces1  = first_half.faces("%Cylinder").size()
        print(f"[Step 1 - First half] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - First half] Expected bbox: {outer_d:.2f} x {outer_d:.2f} x {half_len:.2f}")
        print(f"[Step 1 - First half] Volume: {vol1:.4f}, Expected: {expected_vol1:.4f}")
        print(f"[Step 1 - First half] Face count: {face_count1} (expected 4: top, bottom, outer cyl, inner cyl)")
        print(f"[Step 1 - First half] Cylindrical faces: {cyl_faces1} (expected 2)")
        print(f"[Step 1 - First half] {'PASS' if abs(bb1.zlen - half_len) < 0.01 and cyl_faces1 == 2 else 'MISMATCH'}")
    
        # --- Step 2: Second half — annular cross-section with large hole, extruded 20mm ---
        result = (
            first_half
            .faces(">Z")
            .workplane()
            .circle(outer_r)          # outer circle (same outer diameter)
            .circle(inner_r_large)    # inner circle (hole) — larger hole
            .extrude(half_len)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (
            math.pi * (outer_r**2 - inner_r_small**2) * half_len +
            math.pi * (outer_r**2 - inner_r_large**2) * half_len
        )
        face_count2 = result.faces().size()
        cyl_faces2  = result.faces("%Cylinder").size()
        print(f"[Step 2 - Full pipe] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Full pipe] Expected bbox: {outer_d:.2f} x {outer_d:.2f} x {2*half_len:.2f}")
        print(f"[Step 2 - Full pipe] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Full pipe] Face count: {face_count2}")
        print(f"[Step 2 - Full pipe] Cylindrical faces: {cyl_faces2} (expected 3: outer, inner-small, inner-large)")
        print(f"[Step 2 - Full pipe] {'PASS' if abs(bb2.zlen - 2*half_len) < 0.01 else 'MISMATCH: Z length wrong'}")
        print(f"[Step 2 - Full pipe] {'PASS' if abs(vol2 - expected_vol2)/expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: Check hole diameters via cylindrical face bounding boxes ---
        cyl_faces_list = result.faces("%Cylinder").vals()
        print(f"[Step 2 - Cylinders] Number of cylindrical faces: {len(cyl_faces_list)}")
        for i, f in enumerate(cyl_faces_list):
            bb_f = f.BoundingBox()
            r_approx = max(bb_f.xlen, bb_f.ylen) / 2
            print(f"  Cyl face {i}: bbox xlen={bb_f.xlen:.3f}, ylen={bb_f.ylen:.3f}, approx radius={r_approx:.3f}")
    
        # --- Final object verification ---
        TOL = 0.1
        solid = result.val()
    
        # Bounding box
        bb = solid.BoundingBox()
        assert abs(bb.xlen - outer_d) < TOL, f"X bbox: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Y bbox: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - 2*half_len) < TOL, f"Z bbox: expected {2*half_len}, got {bb.zlen}"
    
        # Volume
        vol_total = solid.Volume()
        expected_vol_total = (
            math.pi * (outer_r**2 - inner_r_small**2) * half_len +
            math.pi * (outer_r**2 - inner_r_large**2) * half_len
        )
        assert abs(vol_total - expected_vol_total) / expected_vol_total < 0.01, \
            f"Volume: expected {expected_vol_total:.2f}, got {vol_total:.2f}"
    
        # Cylindrical faces: outer (1) + inner small (1) + inner large (1) = 3
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl == 3, f"Cylindrical faces: expected 3, got {n_cyl}"
    
        # Hole ratio check: large / small = 3/2
        ratio = inner_d_large / inner_d_small
        assert abs(ratio - 1.5) < 0.001, f"Hole diameter ratio: expected 1.5 (large/small), got {ratio}"
    
        # Small hole: point at center of first half should be inside the hole (not solid)
        # radius=0 is inside the small hole (r=4mm)
        pt_in_small_hole = (0.0, 0.0, half_len / 2)
        assert not solid.isInside(pt_in_small_hole), \
            f"Point {pt_in_small_hole} should be inside the small hole (not solid material)"
    
        # Large hole: point at center of second half should be inside the hole (not solid)
        # radius=0 is inside the large hole (r=6mm)
        pt_in_large_hole = (0.0, 0.0, half_len + half_len / 2)
        assert not solid.isInside(pt_in_large_hole), \
            f"Point {pt_in_large_hole} should be inside the large hole (not solid material)"
    
        # Wall material check — first half: point in wall (radius between inner_r_small and outer_r)
        # Use radius = (inner_r_small + outer_r) / 2 = (4 + 10) / 2 = 7mm
        pt_in_wall_first = (7.0, 0.0, half_len / 2)
        assert solid.isInside(pt_in_wall_first), \
            f"Point {pt_in_wall_first} should be inside the pipe wall of first half"
    
        # Wall material check — second half: point in wall (radius between inner_r_large and outer_r)
        # Use radius = (inner_r_large + outer_r) / 2 = (6 + 10) / 2 = 8mm
        pt_in_wall_second = (8.0, 0.0, half_len + half_len / 2)
        assert solid.isInside(pt_in_wall_second), \
            f"Point {pt_in_wall_second} should be inside the pipe wall of second half"
    
        # Point between inner_r_small and inner_r_large in the SECOND half should be in the large hole
        # radius = 5mm is > inner_r_small (4mm) but < inner_r_large (6mm) → inside large hole
        pt_in_large_hole_annular = (5.0, 0.0, half_len + half_len / 2)
        assert not solid.isInside(pt_in_large_hole_annular), \
            f"Point {pt_in_large_hole_annular} at r=5mm in second half should be inside large hole (not solid)"
    
        # Point at radius 5mm in the FIRST half should be inside the wall (small hole r=4mm < 5mm < outer r=10mm)
        pt_in_wall_first_r5 = (5.0, 0.0, half_len / 2)
        assert solid.isInside(pt_in_wall_first_r5), \
            f"Point {pt_in_wall_first_r5} at r=5mm in first half should be inside wall (small hole r=4mm)"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00039681/gpt_generated.stl')
