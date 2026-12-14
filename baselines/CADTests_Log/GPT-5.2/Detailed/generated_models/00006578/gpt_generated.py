import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.5
        W = 1.02857
        H = 0.17143
    
        hole_d = 0.095635
        inset_L = 0.263507
        inset_W = 0.219429
    
        # Derived hole center coordinates (part is centered at origin)
        x0 = (L / 2.0) - inset_L
        y0 = (W / 2.0) - inset_W
        hole_pts = [(-x0, -y0), (-x0, y0), (x0, -y0), (x0, y0)]
    
        TOL = 1e-4
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L * W * H
        print("[Step 1 - Base prism] BoundingBox (xlen,ylen,zlen): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} | Expected: {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"[Step 1 - Base prism] Volume: {vol1:.9f} | Expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Base prism] Faces: {result.faces().size()} | Expected: 6")
        print("[Step 1 - Base prism] " +
              ("PASS" if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL) else "MISMATCH: dimensions"))
        print("[Step 1 - Base prism] " +
              ("PASS" if abs(vol1 - expected_vol1) / expected_vol1 < 1e-6 else "MISMATCH: volume"))
    
        # --- Step 2: Four through-holes on top face, inset from edges ---
        # Select top face, create a workplane, push hole center points, cut holes thru all
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)  # through-hole by default
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        cyl_faces = result.faces("%Cylinder").size()
        hole_r = hole_d / 2.0
        expected_hole_vol = 4.0 * math.pi * (hole_r ** 2) * H
        expected_vol2 = expected_vol1 - expected_hole_vol
        print("[Step 2 - Holes] Hole centers (x0,y0): "
              f"x0={x0:.6f}, y0={y0:.6f} | Insets: ({inset_L:.6f}, {inset_W:.6f})")
        print("[Step 2 - Holes] BoundingBox (xlen,ylen,zlen): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} | Expected unchanged: {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} | Expected: 4")
        print(f"[Step 2 - Holes] Volume: {vol2:.9f} | Expected approx: {expected_vol2:.9f}")
        print("[Step 2 - Holes] " +
              ("PASS" if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - H) < TOL) else "MISMATCH: bbox changed"))
        print("[Step 2 - Holes] " +
              ("PASS" if cyl_faces == 4 else "MISMATCH: cylindrical face count"))
        print("[Step 2 - Holes] " +
              ("PASS" if abs(vol2 - expected_vol2) / expected_vol1 < 0.01 else "MISMATCH: volume not within 1% of expected"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall length (X) expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y) expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z) expected {H}, got {bb.zlen}"
    
        # Hole verification: 4 cylindrical faces (through holes)
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final == 4, f"Expected 4 cylindrical faces for 4 holes, got {cyl_faces_final}"
    
        # Volume check (allow small kernel tolerance)
        vol = solid.Volume()
        expected_hole_vol = 4.0 * math.pi * (hole_r ** 2) * H
        expected_total_vol = expected_vol1 - expected_hole_vol
        rel_err = abs(vol - expected_total_vol) / expected_vol1
        assert rel_err < 0.01, f"Volume expected ~{expected_total_vol}, got {vol} (rel err vs base {rel_err:.4%})"
    
        # Check that the 4 hole centerpoints are actually voids: sample points at mid-height inside each hole
        # (Workplane centered solid => top at +H/2, bottom at -H/2)
        z_mid = 0.0
        for (x, y) in hole_pts:
            inside = solid.isInside((x, y, z_mid), tolerance=1e-6)
            assert inside is False, f"Point at hole center {(x,y,z_mid)} should be in void (not inside solid), but isInside returned {inside}"
    
        # Check that a point well inside the solid away from holes is solid
        assert solid.isInside((0, 0, 0), tolerance=1e-6) is True, "Origin should be inside the solid material"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00006578/gpt_generated.stl')
