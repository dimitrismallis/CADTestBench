import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-4
    
        # --- Parameters ---
        # Cylinder 1 (top)
        h1 = 0.248985
        d1 = 0.192096
        r1 = d1 / 2  # 0.096048
    
        # Cylinder 2 (middle)
        h2 = 0.220645
        d2 = 0.13302
        r2 = d2 / 2  # 0.06651
    
        # Cylinder 3 (bottom)
        h3 = 0.070261
        d3 = 0.250707
        r3 = d3 / 2  # 0.1253535
    
        # Central hole
        h_total = h1 + h2 + h3  # 0.539891
        d_hole = 0.098666
        r_hole = d_hole / 2  # 0.049333
    
        print(f"[Params] h1={h1}, d1={d1}, r1={r1}")
        print(f"[Params] h2={h2}, d2={d2}, r2={r2}")
        print(f"[Params] h3={h3}, d3={d3}, r3={r3}")
        print(f"[Params] h_total={h_total:.6f} (expected 0.539891)")
        print(f"[Params] d_hole={d_hole}, r_hole={r_hole}")
    
        # Z positions (building bottom-up):
        # Cylinder 3: z_base=0, z_top=h3
        # Cylinder 2: z_base=h3, z_top=h3+h2
        # Cylinder 1: z_base=h3+h2, z_top=h3+h2+h1 = h_total
        z3_center = h3 / 2
        z2_center = h3 + h2 / 2
        z1_center = h3 + h2 + h1 / 2
    
        print(f"[Params] z3_center={z3_center:.6f}")
        print(f"[Params] z2_center={z2_center:.6f}")
        print(f"[Params] z1_center={z1_center:.6f}")
    
        # Radii summary for test point selection
        print(f"[Params] r_hole={r_hole:.6f}, r2={r2:.6f}, r1={r1:.6f}, r3={r3:.6f}")
        # At z=h_total/2 (inside cyl2 region), valid solid region: r_hole < r < r2
        # r_hole=0.049333, r2=0.06651 => midpoint ~ 0.058
        # At z=h3/2 (inside cyl3 region), valid solid region: r_hole < r < r3
        # r_hole=0.049333, r3=0.1253535 => midpoint ~ 0.087
    
        # --- Step 1: Create Cylinder 1 (top) ---
        cyl1 = cq.Workplane("XY").workplane(offset=z1_center).cylinder(h1, r1)
    
        # --- Debug: Step 1 ---
        bb1 = cyl1.val().BoundingBox()
        vol1 = cyl1.val().Volume()
        expected_vol1 = math.pi * r1**2 * h1
        print(f"\n[Step 1 - Cyl1] BBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Cyl1] Expected: x={d1:.6f}, y={d1:.6f}, z={h1:.6f}")
        print(f"[Step 1 - Cyl1] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Cyl1] {'PASS' if abs(bb1.zlen - h1) < TOL and abs(bb1.xlen - d1) < TOL else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create Cylinder 2 (middle) ---
        cyl2 = cq.Workplane("XY").workplane(offset=z2_center).cylinder(h2, r2)
    
        # --- Debug: Step 2 ---
        bb2 = cyl2.val().BoundingBox()
        vol2 = cyl2.val().Volume()
        expected_vol2 = math.pi * r2**2 * h2
        print(f"\n[Step 2 - Cyl2] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cyl2] Expected: x={d2:.6f}, y={d2:.6f}, z={h2:.6f}")
        print(f"[Step 2 - Cyl2] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Cyl2] {'PASS' if abs(bb2.zlen - h2) < TOL and abs(bb2.xlen - d2) < TOL else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Create Cylinder 3 (bottom) ---
        cyl3 = cq.Workplane("XY").workplane(offset=z3_center).cylinder(h3, r3)
    
        # --- Debug: Step 3 ---
        bb3 = cyl3.val().BoundingBox()
        vol3 = cyl3.val().Volume()
        expected_vol3 = math.pi * r3**2 * h3
        print(f"\n[Step 3 - Cyl3] BBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Cyl3] Expected: x={d3:.6f}, y={d3:.6f}, z={h3:.6f}")
        print(f"[Step 3 - Cyl3] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Cyl3] {'PASS' if abs(bb3.zlen - h3) < TOL and abs(bb3.xlen - d3) < TOL else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 4: Union all three cylinders ---
        assembly = cyl1.union(cyl2).union(cyl3)
    
        # --- Debug: Step 4 ---
        bb_asm = assembly.val().BoundingBox()
        vol_asm = assembly.val().Volume()
        expected_vol_asm = expected_vol1 + expected_vol2 + expected_vol3
        print(f"\n[Step 4 - Union] BBox: x={bb_asm.xlen:.6f}, y={bb_asm.ylen:.6f}, z={bb_asm.zlen:.6f}")
        print(f"[Step 4 - Union] Expected z: {h_total:.6f}")
        print(f"[Step 4 - Union] Expected x (max diameter): {d3:.6f}")
        print(f"[Step 4 - Union] Volume: {vol_asm:.6f}, Expected: {expected_vol_asm:.6f}")
        print(f"[Step 4 - Union] Z PASS: {abs(bb_asm.zlen - h_total) < TOL}")
        print(f"[Step 4 - Union] X PASS: {abs(bb_asm.xlen - d3) < TOL}")
    
        # --- Step 5: Cut central hole through entire assembly ---
        # The hole is centered at x=0, y=0, going from z=0 to z=h_total
        z_hole_center = h_total / 2
        hole_cyl = cq.Workplane("XY").workplane(offset=z_hole_center).cylinder(h_total, r_hole)
    
        result = assembly.cut(hole_cyl)
    
        # --- Debug: Step 5 ---
        bb_res = result.val().BoundingBox()
        vol_res = result.val().Volume()
        vol_hole = math.pi * r_hole**2 * h_total
        expected_vol_res = expected_vol_asm - vol_hole
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 5 - Hole] BBox: x={bb_res.xlen:.6f}, y={bb_res.ylen:.6f}, z={bb_res.zlen:.6f}")
        print(f"[Step 5 - Hole] Volume: {vol_res:.6f}, Expected: {expected_vol_res:.6f}")
        print(f"[Step 5 - Hole] Cylindrical faces: {cyl_faces}")
        print(f"[Step 5 - Hole] Z PASS: {abs(bb_res.zlen - h_total) < TOL}")
        print(f"[Step 5 - Hole] Vol PASS: {abs(vol_res - expected_vol_res) / expected_vol_res < 0.01}")
    
        # Check hole exists: center axis should be outside solid
        center_point = (0, 0, h_total / 2)
        is_inside_center = result.val().isInside(center_point)
        print(f"[Step 5 - Hole] Center point (0,0,{h_total/2:.4f}) inside solid: {is_inside_center} (expected False)")
    
        # Check solid material exists in cyl2 region (z ~ h_total/2):
        # At z=h_total/2, we're in cyl2 (r2=0.06651). Pick x between r_hole and r2.
        # r_hole=0.049333, r2=0.06651 => use x=0.058 (midpoint)
        x_test_cyl2 = (r_hole + r2) / 2  # midpoint between hole wall and cyl2 outer wall
        mid_point_cyl2 = (x_test_cyl2, 0, h_total / 2)
        is_inside_cyl2 = result.val().isInside(mid_point_cyl2)
        print(f"[Step 5 - Hole] Cyl2 mid-wall point ({x_test_cyl2:.5f}, 0, {h_total/2:.4f}) inside solid: {is_inside_cyl2} (expected True)")
    
        # Check solid material exists in cyl3 region (z ~ h3/2):
        x_test_cyl3 = (r_hole + r3) / 2  # midpoint between hole wall and cyl3 outer wall
        mid_point_cyl3 = (x_test_cyl3, 0, h3 / 2)
        is_inside_cyl3 = result.val().isInside(mid_point_cyl3)
        print(f"[Step 5 - Hole] Cyl3 mid-wall point ({x_test_cyl3:.5f}, 0, {h3/2:.4f}) inside solid: {is_inside_cyl3} (expected True)")
    
        # Check solid material exists in cyl1 region (z ~ h3+h2+h1/2):
        x_test_cyl1 = (r_hole + r1) / 2  # midpoint between hole wall and cyl1 outer wall
        mid_point_cyl1 = (x_test_cyl1, 0, h3 + h2 + h1 / 2)
        is_inside_cyl1 = result.val().isInside(mid_point_cyl1)
        print(f"[Step 5 - Hole] Cyl1 mid-wall point ({x_test_cyl1:.5f}, 0, {h3+h2+h1/2:.4f}) inside solid: {is_inside_cyl1} (expected True)")
    
        # --- Final object verification ---
        TOL_TIGHT = 1e-3
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - d3) < TOL_TIGHT, f"X extent: expected {d3}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - d3) < TOL_TIGHT, f"Y extent: expected {d3}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - h_total) < TOL_TIGHT, f"Z extent: expected {h_total}, got {bb_final.zlen}"
    
        # Z range: bottom at 0, top at h_total
        assert abs(bb_final.zmin) < TOL_TIGHT, f"Z min: expected 0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - h_total) < TOL_TIGHT, f"Z max: expected {h_total}, got {bb_final.zmax}"
    
        # Volume check
        vol_final = result.val().Volume()
        vol_hole_final = math.pi * r_hole**2 * h_total
        expected_vol_final = expected_vol_asm - vol_hole_final
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Hole check: center axis should be outside solid
        assert not result.val().isInside((0, 0, h_total / 2)), \
            "Center axis point should be in the hole (outside solid)"
    
        # Solid material checks in each cylinder region
        assert result.val().isInside(mid_point_cyl2), \
            f"Cyl2 mid-wall point {mid_point_cyl2} should be inside solid (r_hole={r_hole:.5f} < x={x_test_cyl2:.5f} < r2={r2:.5f})"
    
        assert result.val().isInside(mid_point_cyl3), \
            f"Cyl3 mid-wall point {mid_point_cyl3} should be inside solid (r_hole={r_hole:.5f} < x={x_test_cyl3:.5f} < r3={r3:.5f})"
    
        assert result.val().isInside(mid_point_cyl1), \
            f"Cyl1 mid-wall point {mid_point_cyl1} should be inside solid (r_hole={r_hole:.5f} < x={x_test_cyl1:.5f} < r1={r1:.5f})"
    
        # Cylindrical faces: at least 4 (3 outer + 1 inner hole, possibly more at transitions)
        cyl_face_count = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical face count: {cyl_face_count}")
        assert cyl_face_count >= 4, f"Expected at least 4 cylindrical faces, got {cyl_face_count}"
    
        # Total height matches sum of three cylinder heights
        assert abs(h_total - 0.539891) < TOL_TIGHT, f"Total height: expected 0.539891, got {h_total}"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00003763/gpt_generated.stl')
