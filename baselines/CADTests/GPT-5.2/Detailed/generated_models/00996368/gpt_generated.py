import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        rect_w = 0.399631
        rect_h = 0.091591
        bump_len = (2.0 / 3.0) * rect_w
        bump_max = 0.188808
        extrude_h = 0.133054
    
        # --- Step 1: Extruded base rectangle (centered) ---
        base_solid = cq.Workplane("XY").rect(rect_w, rect_h).extrude(extrude_h)
    
        # --- Step 2: Extruded semi-hex bump solid, attached to rectangle's +Y edge ---
        x_left = -rect_w / 2.0
        y_top = rect_h / 2.0
    
        x0 = x_left
        x1 = x_left + bump_len
    
        x_sh_r = x0 + 0.85 * (x1 - x0)
        x_top_r = x0 + 0.65 * (x1 - x0)
        x_top_l = x0 + 0.35 * (x1 - x0)
        x_sh_l = x0 + 0.15 * (x1 - x0)
    
        y_peak = y_top + bump_max
        y_sh = y_top + 0.60 * bump_max
    
        bump_pts_hex = [
            (x0, y_top),
            (x1, y_top),
            (x_sh_r, y_sh),
            (x_top_r, y_peak),
            (x_top_l, y_peak),
            (x_sh_l, y_sh),
        ]
    
        bump_solid = cq.Workplane("XY").polyline(bump_pts_hex).close().extrude(extrude_h)
    
        # --- Step 3: Union solids to form the final object ---
        result = base_solid.union(bump_solid)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_x = rect_w
        exp_y = rect_h + bump_max
        exp_z = extrude_h
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        exp_ymin = -rect_h / 2.0
        exp_ymax = rect_h / 2.0 + bump_max
        assert abs(bb.ymin - exp_ymin) < TOL, f"Y min: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"Y max: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h) < TOL, f"Z max: expected {extrude_h}, got {bb.zmax}"
    
        # Volume check
        rect_area = rect_w * rect_h
    
        def poly_area(pts):
            a = 0.0
            n = len(pts)
            for i in range(n):
                x1_, y1_ = pts[i]
                x2_, y2_ = pts[(i + 1) % n]
                a += x1_ * y2_ - x2_ * y1_
            return abs(a) * 0.5
    
        bump_area = poly_area(bump_pts_hex)
        exp_vol = (rect_area + bump_area) * extrude_h
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-3, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Should be a single solid after union
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Containment checks
        z_mid = extrude_h / 2.0
        inside_bump_pt = (x0 + 0.5 * (x1 - x0), y_top + 0.8 * bump_max, z_mid)
        assert solid.isInside(inside_bump_pt, tolerance=1e-6), f"Containment: expected point {inside_bump_pt} inside solid"
    
        outside_pt = (rect_w / 2.0 + 0.01, 0.0, z_mid)
        assert not solid.isInside(outside_pt, tolerance=1e-6), f"Containment: expected point {outside_pt} outside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00996368/gpt_generated.stl')
