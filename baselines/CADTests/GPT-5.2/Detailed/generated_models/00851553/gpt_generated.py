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
        # Units are treated as mm by CadQuery; the prompt's "units" are used directly as mm here.
    
        # --- Parameters (from prompt) ---
        L_top = 1.05974
        W_top = 0.362338
        H_top = W_top  # depth/height of top block extrusion
    
        L_pocket = 0.954546
        W_pocket = 0.261039
        D_pocket = 0.314632  # depth of cut (from underside)
    
        leg_L = 0.041039
        leg_W = 0.136796
        leg_H = 0.314632
    
        rod_D = 0.108522
        rod_R = rod_D / 2.0
    
        # Rod placed near leg bottoms, but still fully inside leg height.
        rod_z_from_bottom = leg_H * 0.25  # arbitrary "near bottom" placement
    
        # --- Step 1: Upper part of bench (solid block) ---
        result = cq.Workplane("XY").box(L_top, W_top, H_top, centered=True)
    
        # --- Step 2: Hollow interior pocket (cut from underside) ---
        # Cut a centered rectangle from the bottom face upward by D_pocket, leaving material at the top.
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .rect(L_pocket, W_pocket)
            .cutBlind(-D_pocket)  # negative from bottom face goes upward into the solid
        )
    
        # --- Step 3: Add left and right legs (downward from underside) ---
        # Leg centers in X located near ends: flush to the outer ends of the top block.
        x_leg_center = (L_top / 2.0) - (leg_L / 2.0)
    
        legs = (
            cq.Workplane("XY")
            .pushPoints([(-x_leg_center, 0.0), (x_leg_center, 0.0)])
            # Create legs as boxes located below the underside of the top.
            # Top block spans Z in [-H_top/2, +H_top/2], so its underside is at z=-H_top/2.
            # Leg spans Z from z=-H_top/2 - leg_H to z=-H_top/2.
            .box(leg_L, leg_W, leg_H, centered=True)
            .translate((0, 0, -H_top/2.0 - leg_H/2.0))
        )
        result = result.union(legs)
    
        # --- Step 4: Add rod between legs near their bottom ends ---
        # Distance between inner faces of legs in X:
        inner_gap = (2.0 * x_leg_center) - leg_L  # (center-to-center) - leg thickness
        rod_len = inner_gap
    
        # Rod center Z: leg bottom is at z=-H_top/2 - leg_H
        z_leg_bottom = -H_top/2.0 - leg_H
        rod_center_z = z_leg_bottom + rod_z_from_bottom
    
        rod = (
            cq.Workplane("YZ")  # normal is X, so cylinder axis along X
            .center(0, rod_center_z)  # Y=0, Z=rod_center_z
            .cylinder(rod_len, rod_R, centered=True)
        )
        result = result.union(rod)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions:
        # X: unchanged by rod (rod spans between legs, within top length), so xlen = L_top
        # Y: top width dominates because leg_W < W_top, rod_D < W_top -> ylen = W_top
        # Z: top height + leg height downwards -> zlen = H_top + leg_H
        exp_xlen = L_top
        exp_ylen = W_top
        exp_zlen = H_top + leg_H
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        # Check Z extents: top block is centered at 0 => top at +H_top/2, legs extend to -H_top/2 - leg_H
        assert abs(bb.zmax - (H_top/2.0)) < TOL, f"Top Z max: expected {H_top/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-H_top/2.0 - leg_H)) < TOL, f"Bottom Z min: expected {-H_top/2.0 - leg_H}, got {bb.zmin}"
    
        # Ensure single solid (everything unioned)
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Symmetry: designed centered in X and Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 5*TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 5*TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Volume check (analytic, within tolerance due to kernel numeric differences)
        V_top = L_top * W_top * H_top
        V_pocket = L_pocket * W_pocket * D_pocket
        V_legs = 2.0 * (leg_L * leg_W * leg_H)
        V_rod = math.pi * (rod_R ** 2) * rod_len
        V_expected = V_top - V_pocket + V_legs + V_rod
        V_actual = solid.Volume()
    
        # Use a relative tolerance; model is small so keep it reasonably tight
        rel_err = abs(V_actual - V_expected) / max(V_expected, 1e-9)
        assert rel_err < 0.03, (
            f"Volume: expected ~{V_expected:.6f}, got {V_actual:.6f} "
            f"(relative error {rel_err:.4%})"
        )
    
        # Rod cylindrical face presence: at least the rod contributes 1 cylindrical face.
        # (No other cylinders were created.) Expect exactly 1 cylindrical face from the rod.
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (rod), got {cyl_faces}"
    
        # Pocket should create an internal bottom planar face at z = -H_top/2 + D_pocket
        # Verify that a point in the pocket void is not inside the solid, and a point just above pocket floor is inside.
        # (Pocket is centered at X=0,Y=0)
        z_void = -H_top/2.0 + D_pocket/2.0
        assert solid.isInside((0, 0, z_void), tolerance=1e-6) is False, (
            f"Pocket void containment: expected point (0,0,{z_void}) to be outside solid"
        )
        z_above_floor = -H_top/2.0 + D_pocket + 0.25*(H_top - D_pocket)
        assert solid.isInside((0, 0, z_above_floor), tolerance=1e-6) is True, (
            f"Material containment: expected point (0,0,{z_above_floor}) to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00851553/gpt_generated.stl')
