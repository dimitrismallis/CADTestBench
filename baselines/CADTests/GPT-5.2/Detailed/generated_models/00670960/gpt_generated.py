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
        # --- Parameters (units as given in prompt) ---
        rect_len = 0.75
        rect_wid = 0.605769
        thickness = 0.018035
    
        trap_base = 0.375
        trap_leg = 0.028846
        base_angle_deg = 45.0
    
        # Slight offset to +Y along the short edge of the rectangle
        trap_center_y_offset = 0.02
    
        # --- Derived trapezium geometry (isosceles) ---
        ang = math.radians(base_angle_deg)
        inset = trap_leg * math.cos(ang)
        trap_h = trap_leg * math.sin(ang)
        trap_top = trap_base - 2.0 * inset
        if trap_top <= 0:
            raise ValueError(f"Computed top base <= 0 ({trap_top}). Check parameters.")
    
        # Trapezium points (2D) with base attached to +X short edge of rectangle
        x_base = rect_len / 2.0
        y0 = trap_center_y_offset
    
        p0 = (x_base, y0 - trap_base / 2.0)              # base-left
        p1 = (x_base, y0 + trap_base / 2.0)              # base-right
        p2 = (x_base + trap_h, y0 + trap_top / 2.0)      # top-right
        p3 = (x_base + trap_h, y0 - trap_top / 2.0)      # top-left
    
        # --- Step 1: Extruded rectangle plate ---
        plate = cq.Workplane("XY").rect(rect_len, rect_wid).extrude(thickness)
    
        # --- Step 2: Extruded trapezium "tab" ---
        tab = (
            cq.Workplane("XY")
            .polyline([p0, p1, p2, p3])
            .close()
            .extrude(thickness)
        )
    
        # --- Step 3: Boolean-union into a single solid ---
        result = plate.union(tab)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_xlen = rect_len + trap_h
        exp_ylen = rect_wid
        exp_zlen = thickness
    
        assert abs(bb.xlen - exp_xlen) < 5 * TOL, f"X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < 5 * TOL, f"Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < 5 * TOL, f"Z length: expected {exp_zlen}, got {bb.zlen}"
    
        exp_xmin = -rect_len / 2.0
        exp_xmax = rect_len / 2.0 + trap_h
        assert abs(bb.xmin - exp_xmin) < 5 * TOL, f"xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < 5 * TOL, f"xmax: expected {exp_xmax}, got {bb.xmax}"
    
        # COM should shift slightly +Y due to trapezium offset
        com = cq.Shape.centerOfMass(solid)
        assert com.y > 0, f"Center of mass y: expected > 0 due to +Y trapezium offset, got {com.y}"
    
        # Volume check:
        # Since trapezium base lies exactly on the rectangle edge (x=+L/2), overlap volume is ~0.
        rect_area = rect_len * rect_wid
        trap_area = (trap_base + trap_top) * 0.5 * trap_h
        exp_vol = (rect_area + trap_area) * thickness
        got_vol = solid.Volume()
        rel_err = abs(got_vol - exp_vol) / exp_vol
        assert rel_err < 0.02, f"Volume: expected ~{exp_vol}, got {got_vol} (rel err {rel_err})"
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("|Z").size() == 2, f"Faces |Z (top+bottom): expected 2, got {result.faces('|Z').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("#Z").size() >= 6, f"Side faces (#Z): expected >= 6, got {result.faces('#Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670960/gpt_generated.stl')
