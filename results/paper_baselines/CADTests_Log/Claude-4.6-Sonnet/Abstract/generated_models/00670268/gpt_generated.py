import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        # Cylinder 1 (large, long)
        r1 = 20.0       # radius
        h1 = 100.0      # height
    
        # Cylinder 2 (small, protruding from top base, slightly below center)
        h2 = h1 / 8.0          # = 12.5
        r2 = (2 * r1) / 4.0    # diameter = 2*r1/4, so radius = r1/4 = 5.0
        offset_y2 = -5.0        # slightly below center (in Y direction)
    
        # Cylinder 3 (concentric with cyl2, protruding from top of cyl2)
        h3 = 2 * h2             # = 25.0
        r3 = r2 / 2.0           # = 2.5
    
        print(f"[Params] Cylinder 1: r={r1}, h={h1}")
        print(f"[Params] Cylinder 2: r={r2}, h={h2}, offset_y={offset_y2}")
        print(f"[Params] Cylinder 3: r={r3}, h={h3}")
    
        # --- Step 1: Create Cylinder 1 (large, long) ---
        # Centered at origin: z from -50 to +50
        cyl1 = cq.Workplane("XY").cylinder(h1, r1)
    
        # --- Debug: Step 1 ---
        bb1 = cyl1.val().BoundingBox()
        vol1 = cyl1.val().Volume()
        expected_vol1 = math.pi * r1**2 * h1
        print(f"\n[Step 1 - Cyl1] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Cyl1] Expected BBox: x={2*r1:.2f}, y={2*r1:.2f}, z={h1:.2f}")
        print(f"[Step 1 - Cyl1] Volume: {vol1:.2f}, Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Cyl1] Faces: {cyl1.faces().size()} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Cyl1] {'PASS' if abs(bb1.zlen - h1) < 0.01 and abs(vol1 - expected_vol1) < 1.0 else 'MISMATCH'}")
    
        # --- Step 2: Create Cylinder 2 (small, on top face, offset slightly below center in Y) ---
        # Cylinder 1 top face is at z = h1/2 = 50
        # Cylinder 2 center (in XY) is at (0, offset_y2) = (0, -5)
        # Cylinder 2 extends from z=50 to z=50+h2=62.5
        # We place it by moving to the top face workplane, then offsetting center
    
        cyl2_center_z = h1 / 2.0 + h2 / 2.0  # center of cyl2 in Z = 50 + 6.25 = 56.25
    
        cyl2 = cq.Workplane("XY", origin=(0, offset_y2, cyl2_center_z)).cylinder(h2, r2)
    
        # --- Debug: Step 2 ---
        bb2 = cyl2.val().BoundingBox()
        vol2 = cyl2.val().Volume()
        expected_vol2 = math.pi * r2**2 * h2
        print(f"\n[Step 2 - Cyl2] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cyl2] Expected BBox: x={2*r2:.2f}, y={2*r2:.2f}, z={h2:.2f}")
        print(f"[Step 2 - Cyl2] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Cyl2] Z range: [{bb2.zmin:.2f}, {bb2.zmax:.2f}] (expected [{h1/2:.2f}, {h1/2+h2:.2f}])")
        print(f"[Step 2 - Cyl2] Y center: {(bb2.ymin+bb2.ymax)/2:.2f} (expected {offset_y2:.2f})")
        print(f"[Step 2 - Cyl2] {'PASS' if abs(bb2.zmin - h1/2) < 0.01 and abs(bb2.zlen - h2) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Create Cylinder 3 (concentric with cyl2, protruding from top of cyl2) ---
        # Cylinder 3 center (in XY) is same as cyl2: (0, offset_y2)
        # Cylinder 3 extends from z=50+h2=62.5 to z=50+h2+h3=87.5
        cyl3_center_z = h1 / 2.0 + h2 + h3 / 2.0  # = 50 + 12.5 + 12.5 = 75.0
    
        cyl3 = cq.Workplane("XY", origin=(0, offset_y2, cyl3_center_z)).cylinder(h3, r3)
    
        # --- Debug: Step 3 ---
        bb3 = cyl3.val().BoundingBox()
        vol3 = cyl3.val().Volume()
        expected_vol3 = math.pi * r3**2 * h3
        print(f"\n[Step 3 - Cyl3] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Cyl3] Expected BBox: x={2*r3:.2f}, y={2*r3:.2f}, z={h3:.2f}")
        print(f"[Step 3 - Cyl3] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        print(f"[Step 3 - Cyl3] Z range: [{bb3.zmin:.2f}, {bb3.zmax:.2f}] (expected [{h1/2+h2:.2f}, {h1/2+h2+h3:.2f}])")
        print(f"[Step 3 - Cyl3] Y center: {(bb3.ymin+bb3.ymax)/2:.2f} (expected {offset_y2:.2f})")
        print(f"[Step 3 - Cyl3] {'PASS' if abs(bb3.zmin - (h1/2+h2)) < 0.01 and abs(bb3.zlen - h3) < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Union all three cylinders ---
        result = cyl1.union(cyl2).union(cyl3)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = expected_vol1 + expected_vol2 + expected_vol3
        print(f"\n[Step 4 - Union] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 4 - Union] Expected Z span: {h1 + h2 + h3:.2f} (from z=-50 to z={h1/2+h2+h3:.2f})")
        print(f"[Step 4 - Union] Volume: {vol:.2f}, Expected ~{expected_vol:.2f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 3)")
        print(f"[Step 4 - Union] {'PASS' if abs(bb.zmin - (-h1/2)) < 0.01 and abs(bb.zmax - (h1/2+h2+h3)) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_final.xlen - 2*r1) < TOL, f"X span: expected {2*r1}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - 2*r1) < TOL, f"Y span: expected {2*r1}, got {bb_final.ylen}"
    
        # Z span: from -h1/2 to h1/2 + h2 + h3
        expected_zmin = -h1 / 2.0
        expected_zmax = h1 / 2.0 + h2 + h3
        assert abs(bb_final.zmin - expected_zmin) < TOL, f"Z min: expected {expected_zmin}, got {bb_final.zmin}"
        assert abs(bb_final.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb_final.zmax}"
    
        # Volume check: sum of three cylinders (no overlap since cyl2 and cyl3 are outside cyl1)
        expected_vol_total = math.pi * r1**2 * h1 + math.pi * r2**2 * h2 + math.pi * r3**2 * h3
        assert abs(vol_final - expected_vol_total) / expected_vol_total < 0.02, \
            f"Volume: expected ~{expected_vol_total:.2f}, got {vol_final:.2f}"
    
        # Cylindrical face count: 3 curved surfaces (one per cylinder)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3, got {cyl_faces}"
    
        # Check cyl2 is offset in Y (not at center)
        # The bounding box Y should be symmetric around 0 (dominated by cyl1)
        assert abs(bb_final.ymin - (-r1)) < TOL, f"Y min: expected {-r1}, got {bb_final.ymin}"
        assert abs(bb_final.ymax - r1) < TOL, f"Y max: expected {r1}, got {bb_final.ymax}"
    
        # Check that cyl3 is concentric with cyl2 (same XY center)
        # Both should have their axis at x=0, y=offset_y2
        # Verify by checking a point on cyl3 axis is inside the result
        cyl3_axis_point = cq.Vector(0, offset_y2, h1/2 + h2 + h3/2)
        assert result.val().isInside(cq.Vector(0, offset_y2, h1/2 + h2 + h3/2)), \
            f"Point on cyl3 axis should be inside the solid"
    
        # Verify cyl2 protrudes from top face of cyl1
        # A point just above cyl1 top face, on cyl2 axis, should be inside
        assert result.val().isInside(cq.Vector(0, offset_y2, h1/2 + h2/2)), \
            f"Point inside cyl2 should be inside the solid"
    
        # A point outside cyl2 radius but above cyl1 top face should NOT be inside
        assert not result.val().isInside(cq.Vector(r1/2, 0, h1/2 + h2/2)), \
            f"Point outside cyl2 above cyl1 top should NOT be inside the solid"
    
        print("\n[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670268/gpt_generated.stl')
