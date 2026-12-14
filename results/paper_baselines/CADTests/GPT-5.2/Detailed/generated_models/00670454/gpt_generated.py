import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --------------------
        # Parameters (units as given in prompt)
        # --------------------
        L = 1.125          # length (X)
        W = 1.5            # width  (Y)
        H = 0.039474       # height (Z)
    
        hole_d = 0.059211
        hole_r = hole_d / 2.0
    
        inset_len = 0.108553  # inset from left edge along length (X)
        inset_wid = 0.098684  # inset from top/bottom edges along width (Y)
    
        # Hole center coordinates (base is centered at origin)
        x_hole = -L / 2.0 + inset_len
        y_hole_top = +W / 2.0 - inset_wid
        y_hole_bot = -W / 2.0 + inset_wid
    
        # --------------------
        # Step 1: Base page (rectangular prism)
        # --------------------
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --------------------
        # Step 2: Two punched holes near left side (through all)
        # --------------------
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(x_hole, y_hole_top), (x_hole, y_hole_bot)])
            .hole(hole_d)
        )
    
        # --------------------
        # --- Final object verification ---
        # --------------------
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Center checks:
        c = solid.Center()
        assert abs(c.y) < TOL, f"Center Y: expected ~0 (symmetry), got {c.y}"
        assert abs(c.z - H/2.0) < TOL, f"Center Z: expected {H/2.0}, got {c.z}"
    
        base_vol = L * W * H
        hole_vol_each = math.pi * (hole_r ** 2) * H
        expected_vol = base_vol - 2.0 * hole_vol_each
    
        expected_cx = (-(2.0 * hole_vol_each * x_hole)) / expected_vol
        assert abs(c.x - expected_cx) < 5e-3, f"Center X: expected {expected_cx}, got {c.x}"
    
        # Cylindrical faces: 2 through-holes => typically 2 cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two through-holes), got {cyl_faces}"
    
        # Hole verification using containment:
        # - Point on hole axis at mid-height must be void (not inside)
        # - A point just outside the hole radius must be inside material
        probe_z = H / 2.0
        outside_dx = hole_r + 0.005  # small margin beyond radius
    
        for (xh, yh, label) in [(x_hole, y_hole_top, "top hole"), (x_hole, y_hole_bot, "bottom hole")]:
            assert not solid.isInside((xh, yh, probe_z), tolerance=1e-6), (
                f"{label}: expected hole center point to be void at {(xh, yh, probe_z)}"
            )
            assert solid.isInside((xh + outside_dx, yh, probe_z), tolerance=1e-6), (
                f"{label}: expected point just outside hole radius to be inside material at {(xh + outside_dx, yh, probe_z)}"
            )
    
        # Ensure material exists away from holes (a point near center should be inside)
        assert solid.isInside((0, 0, probe_z), tolerance=1e-6), (
            f"Material check: expected point (0,0,{probe_z}) to be inside solid"
        )
    
        # Volume check
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_vol} (base {base_vol} - holes {2.0*hole_vol_each}), "
            f"got {actual_vol}, rel_err={rel_err}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670454/gpt_generated.stl')
