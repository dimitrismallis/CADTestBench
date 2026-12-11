import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Cylinder 1 (reference)
        r1 = 20.0   # radius
        h1 = 30.0   # height
    
        # Cylinder 2 (same height, smaller diameter)
        r2 = 10.0   # radius (smaller than r1)
        h2 = 30.0   # height (same as h1)
    
        # Cylinder 3 (shorter height, larger diameter)
        r3 = 30.0   # radius (larger than r1 and r2)
        h3 = 15.0   # height (shorter than h1 and h2)
    
        # Cutout (small circular hole through all three)
        r_cut = 3.0  # radius of cutout
    
        # Layout (stacked along Z):
        # Cyl1: z = 0 to h1 (top)
        # Cyl2: z = -h2 to 0 (middle, below Cyl1)
        # Cyl3: z = -h2-h3 to -h2 (bottom, below Cyl2)
        total_height = h1 + h2 + h3  # 75mm
    
        # --- Step 1: Create Cylinder 1 ---
        # Centered=False in Z so it goes from z=0 to z=h1
        cyl1 = cq.Workplane("XY").cylinder(h1, r1)
        # cylinder() centers by default, so it goes from -h1/2 to h1/2
        # Let's use centered=(True, True, False) to place base at z=0
        cyl1 = cq.Workplane("XY").cylinder(h1, r1, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb1 = cyl1.val().BoundingBox()
        vol1 = cyl1.val().Volume()
        expected_vol1 = math.pi * r1**2 * h1
        print(f"[Step 1 - Cyl1] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Cyl1] Expected: x={2*r1:.2f}, y={2*r1:.2f}, z={h1:.2f}")
        print(f"[Step 1 - Cyl1] Volume: {vol1:.2f}, Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Cyl1] {'PASS' if abs(bb1.zlen - h1) < 0.1 and abs(bb1.xlen - 2*r1) < 0.1 else 'MISMATCH: Cyl1 dimensions wrong'}")
    
        # --- Step 2: Create Cylinder 2 (same height, smaller diameter, below Cyl1) ---
        # Cyl2 base at z=0, extends downward to z=-h2
        # We'll create it at z=-h2 with centered=(True,True,False)
        cyl2 = cq.Workplane("XY", origin=(0, 0, -h2)).cylinder(h2, r2, centered=(True, True, False))
    
        # --- Debug: Step 2 ---
        bb2 = cyl2.val().BoundingBox()
        vol2 = cyl2.val().Volume()
        expected_vol2 = math.pi * r2**2 * h2
        print(f"[Step 2 - Cyl2] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cyl2] Expected: x={2*r2:.2f}, y={2*r2:.2f}, z={h2:.2f}")
        print(f"[Step 2 - Cyl2] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Cyl2] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f}")
        print(f"[Step 2 - Cyl2] {'PASS' if abs(bb2.zmin - (-h2)) < 0.1 and abs(bb2.zmax - 0.0) < 0.1 else 'MISMATCH: Cyl2 position wrong'}")
    
        # --- Step 3: Create Cylinder 3 (shorter height, larger diameter, below Cyl2) ---
        # Cyl3 base at z=-h2, extends downward to z=-h2-h3
        cyl3 = cq.Workplane("XY", origin=(0, 0, -h2 - h3)).cylinder(h3, r3, centered=(True, True, False))
    
        # --- Debug: Step 3 ---
        bb3 = cyl3.val().BoundingBox()
        vol3 = cyl3.val().Volume()
        expected_vol3 = math.pi * r3**2 * h3
        print(f"[Step 3 - Cyl3] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Cyl3] Expected: x={2*r3:.2f}, y={2*r3:.2f}, z={h3:.2f}")
        print(f"[Step 3 - Cyl3] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        print(f"[Step 3 - Cyl3] zmin={bb3.zmin:.2f}, zmax={bb3.zmax:.2f}")
        print(f"[Step 3 - Cyl3] {'PASS' if abs(bb3.zmin - (-h2-h3)) < 0.1 and abs(bb3.zmax - (-h2)) < 0.1 else 'MISMATCH: Cyl3 position wrong'}")
    
        # --- Step 4: Union all three cylinders ---
        combined = cyl1.union(cyl2).union(cyl3)
    
        # --- Debug: Step 4 ---
        bb_comb = combined.val().BoundingBox()
        vol_comb = combined.val().Volume()
        expected_vol_comb = expected_vol1 + expected_vol2 + expected_vol3
        print(f"[Step 4 - Union] BoundingBox: x={bb_comb.xlen:.2f}, y={bb_comb.ylen:.2f}, z={bb_comb.zlen:.2f}")
        print(f"[Step 4 - Union] Expected total z span: {total_height:.2f}")
        print(f"[Step 4 - Union] Volume: {vol_comb:.2f}, Expected: {expected_vol_comb:.2f}")
        print(f"[Step 4 - Union] zmin={bb_comb.zmin:.2f}, zmax={bb_comb.zmax:.2f}")
        print(f"[Step 4 - Union] {'PASS' if abs(bb_comb.zlen - total_height) < 0.1 else 'MISMATCH: combined height wrong'}")
    
        # --- Step 5: Create central cutout through all three cylinders ---
        # The cutout runs from z=-h2-h3 to z=h1 (full length = total_height)
        # We create a cylinder for cutting centered at z=(h1 - h2 - h3)/2
        z_cut_center = (h1 - h2 - h3) / 2.0  # midpoint of total span
        cut_cyl = cq.Workplane("XY", origin=(0, 0, z_cut_center)).cylinder(total_height, r_cut)
    
        result = combined.cut(cut_cyl)
    
        # --- Debug: Step 5 ---
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        vol_cut = math.pi * r_cut**2 * total_height
        expected_vol_final = expected_vol_comb - vol_cut
        print(f"[Step 5 - Cutout] BoundingBox: x={bb_final.xlen:.2f}, y={bb_final.ylen:.2f}, z={bb_final.zlen:.2f}")
        print(f"[Step 5 - Cutout] Volume: {vol_final:.2f}, Expected: {expected_vol_final:.2f}")
        print(f"[Step 5 - Cutout] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 5 - Cutout] {'PASS' if abs(vol_final - expected_vol_final) / expected_vol_final < 0.01 else 'MISMATCH: volume after cutout wrong'}")
    
        # --- Final object verification ---
        TOL = 0.5  # mm tolerance for geometry checks
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - 2*r3) < TOL, f"X span: expected {2*r3}, got {bb.xlen}"
        assert abs(bb.ylen - 2*r3) < TOL, f"Y span: expected {2*r3}, got {bb.ylen}"
        assert abs(bb.zlen - total_height) < TOL, f"Z span: expected {total_height}, got {bb.zlen}"
        assert abs(bb.zmax - h1) < TOL, f"Z max: expected {h1}, got {bb.zmax}"
        assert abs(bb.zmin - (-h2 - h3)) < TOL, f"Z min: expected {-(h2+h3)}, got {bb.zmin}"
    
        # Volume check
        vol = result.val().Volume()
        vol_cut = math.pi * r_cut**2 * total_height
        expected_vol = (math.pi * r1**2 * h1 +
                        math.pi * r2**2 * h2 +
                        math.pi * r3**2 * h3 -
                        vol_cut)
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {vol:.2f}"
    
        # Cylindrical faces: 3 outer cylinders + 1 inner cutout = 4 cylindrical faces
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4, got {cyl_faces}"
    
        # Planar faces: top of cyl1, annular rings at cyl1/cyl2 junction,
        # annular ring at cyl2/cyl3 junction, bottom of cyl3 = 4 planar faces
        planar_faces = result.faces('%Plane').size()
        print(f"[Final] Planar faces: {planar_faces}")
        assert planar_faces >= 4, f"Planar faces: expected at least 4, got {planar_faces}"
    
        # Check cutout exists: a point at center should be outside the solid
        solid = result.val()
        center_point = (0, 0, 0)  # center of the cutout at z=0
        assert not solid.isInside(center_point), \
            "Center point should be outside (inside the cutout hole)"
    
        # Check that a point inside Cyl1 (but not in cutout) is inside the solid
        point_in_cyl1 = (r1 * 0.5, 0, h1 * 0.5)
        assert solid.isInside(point_in_cyl1), \
            f"Point {point_in_cyl1} should be inside Cyl1"
    
        # Check that a point inside Cyl3 (but not in cutout) is inside the solid
        point_in_cyl3 = (r3 * 0.5, 0, -h2 - h3 * 0.5)
        assert solid.isInside(point_in_cyl3), \
            f"Point {point_in_cyl3} should be inside Cyl3"
    
        # Check that a point outside all cylinders is outside the solid
        point_outside = (r3 + 5, 0, 0)
        assert not solid.isInside(point_outside), \
            f"Point {point_outside} should be outside all cylinders"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00003763/gpt_generated.stl')
