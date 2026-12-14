import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        h_cyl = 1.5
        d_cyl = 0.6
        r_cyl = d_cyl / 2.0
    
        cut_len = 0.235  # along +X from center
        cut_wid = d_cyl  # full diameter in Y
        cut_hgt = 0.292  # down from top
    
        TOL = 1e-3
    
        # --- Step 1: Base cylinder (height 1.5, diameter 0.6) ---
        # Make cylinder centered at origin in Z (default), so top is at +h/2
        result = cq.Workplane("XY").cylinder(h_cyl, r_cyl)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = math.pi * (r_cyl**2) * h_cyl
        print(f"[Step 1 - Cylinder] BoundingBox (x,y,z): {bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} | expected: {d_cyl:.6f}, {d_cyl:.6f}, {h_cyl:.6f}")
        print(f"[Step 1 - Cylinder] Volume: {vol1:.9f} | expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Cylinder] Faces: {result.faces().size()} | (typical cylinder: 3 faces)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} | expected: 1")
        print(f"[Step 1 - Cylinder] {'PASS' if (abs(bb1.xlen-d_cyl)<TOL and abs(bb1.ylen-d_cyl)<TOL and abs(bb1.zlen-h_cyl)<TOL) else 'MISMATCH: cylinder dimensions'}")
    
        # --- Step 2: Cut a rectangular portion from the top, starting at top center and extending downward ---
        # We will cut a box of size (cut_len x cut_wid x cut_hgt) positioned so:
        # - Its top face coincides with cylinder top at z=+h_cyl/2
        # - It spans x from 0 to +cut_len (starts at top center in X)
        # - It spans full width in Y, centered: y in [-cut_wid/2, +cut_wid/2]
        # - It extends downwards by cut_hgt: z from (top - cut_hgt) to top
        #
        # Achieve by creating a box centered at (x=cut_len/2, y=0, z=top - cut_hgt/2)
        z_top = h_cyl / 2.0
        cut_center = (cut_len / 2.0, 0.0, z_top - cut_hgt / 2.0)
        cutter = cq.Workplane("XY").box(cut_len, cut_wid, cut_hgt, centered=True).translate(cut_center)
    
        # Apply cut
        result = result.cut(cutter)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        cut_box_vol = cut_len * cut_wid * cut_hgt
        # actual removed volume is <= box volume (intersection with cylinder)
        print(f"[Step 2 - Top cut] BoundingBox (x,y,z): {bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} | expected unchanged: {d_cyl:.6f}, {d_cyl:.6f}, {h_cyl:.6f}")
        print(f"[Step 2 - Top cut] Volume: {vol2:.9f} | was: {vol1:.9f} | delta: {(vol1-vol2):.9f} | cutter box vol: {cut_box_vol:.9f}")
        print(f"[Step 2 - Top cut] Faces: {result.faces().size()} | Cylindrical faces: {result.faces('%Cylinder').size()} (should remain 1)")
        print(f"[Step 2 - Top cut] {'PASS' if (abs(bb2.xlen-d_cyl)<TOL and abs(bb2.ylen-d_cyl)<TOL and abs(bb2.zlen-h_cyl)<TOL and vol2 < vol1) else 'MISMATCH: bbox changed or volume not reduced'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions should remain the cylinder's envelope
        assert abs(bb.xlen - d_cyl) < TOL, f"Overall X length: expected {d_cyl}, got {bb.xlen}"
        assert abs(bb.ylen - d_cyl) < TOL, f"Overall Y length: expected {d_cyl}, got {bb.ylen}"
        assert abs(bb.zlen - h_cyl) < TOL, f"Overall Z length: expected {h_cyl}, got {bb.zlen}"
    
        # Ensure we still have the outer cylindrical face (the curved side)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer wall), got {cyl_faces}"
    
        # Volume sanity: must be less than original, but removed amount cannot exceed cutter volume
        removed = vol1 - final.Volume()
        assert removed > 0, f"Removed volume: expected > 0, got {removed}"
        assert removed <= cut_box_vol + 1e-6, f"Removed volume: expected <= cutter box vol {cut_box_vol}, got {removed}"
    
        # Spot-check that the cut reaches the top center and goes downward:
        # point slightly inside the cutter region should now be outside the solid.
        # Choose a point near the top face, small +X, y=0, just below top.
        test_point_removed = (cut_len * 0.5, 0.0, z_top - cut_hgt * 0.5)
        assert not final.isInside(test_point_removed, tolerance=1e-6), (
            f"Cut region containment: expected point {test_point_removed} to be outside solid after cut"
        )
    
        # And a point on the opposite side (negative X) near the top should still be inside the cylinder.
        test_point_kept = (-r_cyl * 0.5, 0.0, z_top - cut_hgt * 0.5)
        assert final.isInside(test_point_kept, tolerance=1e-6), (
            f"Kept region containment: expected point {test_point_kept} to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00001615/gpt_generated.stl')
