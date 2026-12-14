import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        H = 0.375
        D_outer = 1.5
        R_outer = D_outer / 2.0
    
        D_hole = 0.237219
        R_hole = D_hole / 2.0
    
        TOL = 1e-3  # geometric tolerance for dimensions in same units
    
        # --- Step 1: Main cylinder (height 0.375, diameter 1.5) ---
        result = cq.Workplane("XY").cylinder(H, R_outer)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = math.pi * (R_outer ** 2) * H
        print("[Step 1 - Main cylinder]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f})")
        print(f"  Expected approx: ({D_outer:.6f}, {D_outer:.6f}, {H:.6f})")
        print(f"  Volume: {vol1:.9f}, expected: {expected_vol1:.9f}")
        print(f"  Faces total: {result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1 outer curved face)")
        dims_ok_1 = (abs(bb1.xlen - D_outer) < TOL and abs(bb1.ylen - D_outer) < TOL and abs(bb1.zlen - H) < TOL)
        vol_ok_1 = abs(vol1 - expected_vol1) / expected_vol1 < 1e-3
        print(f"  PASS/MISMATCH: {'PASS' if (dims_ok_1 and vol_ok_1) else 'MISMATCH'}")
    
        # --- Step 2: Central circular cutout (through-hole, diameter 0.237219) ---
        # "Cutout at the center" interpreted as a through-hole along Z at cylinder axis.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(D_hole)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_hole_vol = math.pi * (R_hole ** 2) * H
        expected_vol2 = expected_vol1 - expected_hole_vol
        print("[Step 2 - Central cutout (through-hole)]")
        print(f"  BoundingBox (xlen,ylen,zlen): ({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f})")
        print(f"  Expected approx (unchanged): ({D_outer:.6f}, {D_outer:.6f}, {H:.6f})")
        print(f"  Volume: {vol2:.9f}, expected: {expected_vol2:.9f}")
        print(f"  Faces total: {result.faces().size()} (expected: 4, adds inner cylindrical face)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2 => outer + inner)")
        dims_ok_2 = (abs(bb2.xlen - D_outer) < TOL and abs(bb2.ylen - D_outer) < TOL and abs(bb2.zlen - H) < TOL)
        vol_ok_2 = abs(vol2 - expected_vol2) / expected_vol2 < 2e-3
        cyl_ok_2 = (result.faces("%Cylinder").size() == 2)
        print(f"  PASS/MISMATCH: {'PASS' if (dims_ok_2 and vol_ok_2 and cyl_ok_2) else 'MISMATCH'}")
    
        # --- Step 3: Debug point-containment checks for the hole ---
        solid3 = result.val()
        # Point at center should be in the hole void => not inside the solid
        center_in = solid3.isInside((0, 0, 0))
        # Point on mid-plane, between hole radius and outer radius, should be inside the solid
        probe_r = (R_hole + R_outer) / 2.0
        probe_in = solid3.isInside((probe_r, 0, 0))
        print("[Step 3 - Hole containment probes]")
        print(f"  isInside(center (0,0,0)): {center_in} (expected: False due to through-hole void)")
        print(f"  isInside(probe ({probe_r:.6f},0,0)): {probe_in} (expected: True within material)")
        print(f"  PASS/MISMATCH: {'PASS' if ((center_in is False) and (probe_in is True)) else 'MISMATCH'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - D_outer) < TOL, f"X size: expected {D_outer}, got {bb.xlen}"
        assert abs(bb.ylen - D_outer) < TOL, f"Y size: expected {D_outer}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z size: expected {H}, got {bb.zlen}"
    
        # Face-type checks: one outer cylinder wall + one inner hole wall
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Center should be at origin (CadQuery cylinder is centered by default)
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, (
            f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Volume check against analytic expectation
        expected_vol = math.pi * (R_outer ** 2) * H - math.pi * (R_hole ** 2) * H
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 2e-3, f"Volume: expected {expected_vol}, got {vol}, rel_err={rel_err}"
    
        # Hole verification via containment tests
        assert solid.isInside((0, 0, 0)) is False, "Hole check: expected center point to be outside solid (in through-hole void)"
        probe_r = (R_hole + R_outer) / 2.0
        assert solid.isInside((probe_r, 0, 0)) is True, (
            f"Hole check: expected point at radius {probe_r} to be inside solid material"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00009044/gpt_generated.stl')
