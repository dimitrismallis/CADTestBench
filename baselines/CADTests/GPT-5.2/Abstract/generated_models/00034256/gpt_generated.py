import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        u_outer_w = 40.0
        u_outer_h = 30.0
    
        wall = 6.0
        u_inner_w = u_outer_w - 2.0 * wall  # 28
        u_inner_h = u_outer_h - wall        # 24 (void up to outer top before cap is added)
    
        cap_w = 52.0
        cap_h = 8.0
    
        thickness = 12.0
    
        # --- Step 1: U-shaped sketch (outer - inner) ---
        # Inner void positioned so its top is flush with outer top (opening to +Y)
        inner_center_y = (u_outer_h / 2.0) - (u_inner_h / 2.0)
        cap_center_y = (u_outer_h / 2.0) - (cap_h / 2.0)
    
        sk = (
            cq.Sketch()
            .rect(u_outer_w, u_outer_h)  # outer filled
            .rect(u_inner_w, u_inner_h, mode="s").moved(0, inner_center_y)  # subtract inner void
            .rect(cap_w, cap_h, mode="a").moved(0, cap_center_y)  # add cap to close top
        )
    
        # --- Step 2: Extrude to 3D ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - cap_w) < TOL, f"Overall X: expected {cap_w}, got {bb.xlen}"
        assert abs(bb.ylen - u_outer_h) < TOL, f"Overall Y: expected {u_outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume expectation:
        # The cap closes the top portion of the void (height cap_h).
        # Therefore, the remaining void height is (u_inner_h - cap_h).
        outer_area = u_outer_w * u_outer_h
        cap_overhang_area = (cap_w - u_outer_w) * cap_h  # extra material outside outer width
        remaining_void_h = u_inner_h - cap_h
        assert remaining_void_h > 0, f"Parameter error: expected remaining_void_h > 0, got {remaining_void_h}"
        void_area = u_inner_w * remaining_void_h
    
        expected_area = outer_area + cap_overhang_area - void_area
        expected_vol = expected_area * thickness
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4%})"
        )
    
        # Face sanity checks
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() >= 2, f"Planar faces: expected >=2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Cavity exists: point well below cap and inside inner width should be outside
        z_mid = 0.0
        y_in_void = (u_outer_h / 2.0) - cap_h - 2.0
        assert solid.isInside((0.0, y_in_void, z_mid), tolerance=1e-6) is False, (
            f"Void check: expected point (0, {y_in_void}, {z_mid}) to be OUTSIDE the solid (in cavity), but it is inside."
        )
    
        # Material exists in leg region
        y_in_leg = -(u_outer_h / 2.0) + (wall / 2.0)
        x_in_leg = -(u_outer_w / 2.0) + (wall / 2.0)
        assert solid.isInside((x_in_leg, y_in_leg, z_mid), tolerance=1e-6) is True, (
            f"Leg check: expected point ({x_in_leg}, {y_in_leg}, {z_mid}) to be INSIDE the solid, but it is outside."
        )
    
        # Cap overhang exists
        x_in_overhang = (u_outer_w / 2.0) + 2.0
        y_in_cap = (u_outer_h / 2.0) - (cap_h / 2.0)
        assert solid.isInside((x_in_overhang, y_in_cap, z_mid), tolerance=1e-6) is True, (
            f"Cap overhang check: expected point ({x_in_overhang}, {y_in_cap}, {z_mid}) to be INSIDE the solid, but it is outside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00034256/gpt_generated.stl')
