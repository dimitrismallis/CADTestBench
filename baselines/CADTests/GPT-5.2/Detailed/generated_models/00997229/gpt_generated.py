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
        # -----------------------------
        # Parameters (given, unitless)
        # -----------------------------
        L = 0.848067      # long rectangle length
        W = 0.197368      # rectangle width
        d_small = 0.157782
        d_large = 0.196626
        hole_d = 0.094737
    
        # Extrusion thickness not specified by prompt; choose a reasonable value
        T = 0.08
    
        r_small = d_small / 2.0
        r_large = d_large / 2.0
        r_hole = hole_d / 2.0
    
        # End-circle centers located at the rectangle ends
        xL = -L / 2.0
        xR =  L / 2.0
    
        # -----------------------------
        # Step 1: Build 2D profile using Sketch API (additive booleans)
        # Rectangle + two circles (different diameters) at each end.
        # -----------------------------
        sk_rect = cq.Sketch().rect(L, W)
        sk_small = cq.Sketch().circle(r_small).moved(x=xL, y=0)
        sk_large = cq.Sketch().circle(r_large).moved(x=xR, y=0)
        sk_profile = sk_rect.face(sk_small, mode="a").face(sk_large, mode="a")
    
        # -----------------------------
        # Step 2: Extrude into 3D
        # -----------------------------
        result = cq.Workplane("XY").placeSketch(sk_profile).extrude(T)
    
        # -----------------------------
        # Step 3: Two through holes centered in the end circles
        # -----------------------------
        result = (
            result.faces(">Z").workplane()
            .pushPoints([(xL, 0.0), (xR, 0.0)])
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        exp_xlen = (xR + r_large) - (xL - r_small)  # L + r_large + r_small
        exp_ylen = max(W, d_large, d_small)
        exp_zlen = T
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        # Center-of-bounding-box checks: Y centered, Z centered at T/2, X shifted due to unequal end radii
        exp_x_center = ((xR + r_large) + (xL - r_small)) / 2.0
        cen = solid.CenterOfBoundBox()
        assert abs(cen.y) < TOL, f"Center Y: expected ~0, got {cen.y}"
        assert abs(cen.z - (T / 2.0)) < TOL, f"Center Z: expected {T/2.0}, got {cen.z}"
        assert abs(cen.x - exp_x_center) < TOL, f"Center X: expected {exp_x_center}, got {cen.x}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Hole verification:
        # Cylindrical faces can be split by the kernel; require at least 2 total.
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >=2 (two through-holes), got {cyl_faces}"
    
        # Verify holes by point-in-solid tests at mid-thickness:
        zmid = T / 2.0
        eps = 1e-4
    
        # At hole centers: should be void (not inside solid)
        for pt in [(xL, 0.0, zmid), (xR, 0.0, zmid)]:
            inside = solid.isInside(pt, tolerance=1e-6)
            assert inside is False, f"Hole center void check at {pt}: expected inside=False, got {inside}"
    
        # Just outside the hole radius (in Y direction), we expect material still exists within each ring:
        # pick a test radius between hole radius and end-circle radius for each end
        test_r_small = (r_hole + r_small) / 2.0
        test_r_large = (r_hole + r_large) / 2.0
        for (x, r_test, tag) in [(xL, test_r_small, "small"), (xR, test_r_large, "large")]:
            pt = (x, r_test - eps, zmid)
            inside = solid.isInside(pt, tolerance=1e-6)
            assert inside is True, f"Ring material check ({tag} end) at {pt}: expected inside=True, got {inside}"
    
        # Volume verification via analytic area of union (band + circles - overlaps) * T - 2 hole cylinders
        a = W / 2.0
    
        def circle_band_overlap(r: float, a: float) -> float:
            # Area of portion of a radius-r circle inside the infinite band |y|<=a
            if a <= 0:
                return 0.0
            if a >= r:
                return math.pi * r * r
            return 2.0 * (a * math.sqrt(r * r - a * a) + r * r * math.asin(a / r))
    
        band_area = L * W
        A_small = math.pi * r_small * r_small
        A_large = math.pi * r_large * r_large
        overlap_small = circle_band_overlap(r_small, a)
        overlap_large = circle_band_overlap(r_large, a)
    
        profile_area_expected = band_area + A_small + A_large - overlap_small - overlap_large
        outer_vol_expected = profile_area_expected * T
        hole_vol_expected = 2.0 * (math.pi * r_hole * r_hole * T)
        vol_expected = outer_vol_expected - hole_vol_expected
    
        vol_actual = solid.Volume()
        rel_err = abs(vol_actual - vol_expected) / max(vol_expected, 1e-12)
        assert rel_err < 0.02, (
            f"Volume: expected ~{vol_expected} (outer {outer_vol_expected} - holes {hole_vol_expected}), "
            f"got {vol_actual}, rel_err {rel_err}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997229/gpt_generated.stl')
