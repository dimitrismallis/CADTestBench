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
        # --- Parameters (meters -> millimeters) ---
        # Upright columns footprint (in XY)
        col_len = 0.05 * 1000.0    # along Y
        col_w   = 0.35 * 1000.0    # along X (nominal)
        # Horizontal section footprint (in XY)
        beam_len = 1.175 * 1000.0  # along Y
        beam_w   = 0.35 * 1000.0   # along X
    
        # Heights (along Z)
        col_h  = 0.725 * 1000.0
        beam_h = 0.025 * 1000.0
    
        # Make upright columns slightly wider than horizontal section (as requested)
        col_w_eff = col_w * 1.05  # 5% wider than the horizontal section
    
        # Derived placement: columns at ends of the beam along Y
        y_off = (beam_len / 2.0) - (col_len / 2.0)
    
        # --- Step 1: Create the horizontal section (top bar of the U) ---
        beam = cq.Workplane("XY").rect(beam_w, beam_len).extrude(beam_h)
    
        # --- Step 2: Create the two upright columns and union with the beam ---
        cols = (
            cq.Workplane("XY")
            .pushPoints([(0.0, -y_off), (0.0, y_off)])
            .rect(col_w_eff, col_len)
            .extrude(col_h)
        )
    
        result = beam.union(cols)
    
        # --- Final object verification ---
        TOL = 0.05  # mm
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_x = col_w_eff
        exp_y = beam_len
        exp_z = col_h
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X: expected {exp_x:.3f} mm, got {bb.xlen:.3f} mm"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y: expected {exp_y:.3f} mm, got {bb.ylen:.3f} mm"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z: expected {exp_z:.3f} mm, got {bb.zlen:.3f} mm"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check (beam + 2 columns - overlaps through beam thickness)
        beam_vol = beam_w * beam_len * beam_h
        col_vol_each = col_w_eff * col_len * col_h
        overlap_each = beam_w * col_len * beam_h
        exp_vol = beam_vol + 2.0 * col_vol_each - 2.0 * overlap_each
    
        got_vol = solid.Volume()
        rel_err = abs(got_vol - exp_vol) / exp_vol
        assert rel_err < 0.01, f"Volume: expected {exp_vol:.1f} mm^3, got {got_vol:.1f} mm^3 (rel err {rel_err:.4f})"
    
        # Symmetry about X=0 and Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-3, f"Center of mass X: expected ~0, got {com.x:.6f} mm"
        assert abs(com.y) < 1e-3, f"Center of mass Y: expected ~0, got {com.y:.6f} mm"
        assert (beam_h/2.0) < com.z < (col_h/2.0), f"Center of mass Z: expected between {beam_h/2:.3f} and {col_h/2:.3f}, got {com.z:.3f} mm"
    
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 14, f"Planar faces: expected at least 14 for prismatic U-shape, got {plane_faces}"
    
        # Gap + material sanity checks
        z_probe = beam_h + 10.0
    
        # In the middle between the columns (y=0) above the beam, should be empty space
        assert not solid.isInside((0.0, 0.0, z_probe), tolerance=1e-6), (
            f"Inner gap: expected point (0,0,{z_probe}) to be outside, but it is inside"
        )
    
        # Inside a column: pick y near one column center and x near outer edge
        x_in_col = bb.xmax - 1.0
        assert solid.isInside((x_in_col, y_off, z_probe), tolerance=1e-6), (
            f"Column material: expected point ({x_in_col:.3f},{y_off:.3f},{z_probe:.3f}) to be inside a column, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00985066/gpt_generated.stl')
