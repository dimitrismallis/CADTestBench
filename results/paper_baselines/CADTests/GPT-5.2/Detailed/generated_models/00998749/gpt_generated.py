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
        # --- Parameters (units as given, with consistent outer/inner relationship) ---
        # Use the larger dimensions as the OUTER footprint (matches "outer dimensions ... match the base")
        # and the smaller ones as the INNER opening ("slightly smaller").
        outer_x = 0.721321   # outer "length"
        outer_y = 0.382387   # outer "width"
        inner_x = 0.440093   # inner opening length
        inner_y = 0.143395   # inner opening width
    
        base_h = 0.143395    # base extrusion height (depth)
        wall_h = 0.131228
        inside_round_r = 0.017381
    
        offset_const = 0.030417
        y_extra = 0.001564
    
        # --- Step 1: Base (outer footprint) ---
        result = cq.Workplane("XY").rect(outer_x, outer_y).extrude(base_h)
    
        # --- Step 2: Walls as a rectangular ring extruded from the top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(outer_x, outer_y)
            .rect(inner_x, inner_y)
            .extrude(wall_h)
        )
    
        # --- Step 3: Round/chamfer inside corners/edge (use fillet on top edges) ---
        result = result.faces(">Z").edges().fillet(inside_round_r)
    
        # --- Step 4: Translate to requested coordinates based on final overall dims ---
        solid_before = result.val()
        bb_before = solid_before.BoundingBox()
        length = bb_before.xlen
        width = bb_before.ylen
        height = bb_before.zlen
    
        tx = length / 2.0 - offset_const
        ty = width / 2.0 - offset_const + y_extra
        tz = height / 2.0
    
        result = result.translate((tx, ty, tz))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid_after = result.val()
        bb_after = solid_after.BoundingBox()
    
        exp_x = outer_x
        exp_y = outer_y
        exp_z = base_h + wall_h
    
        assert abs(bb_after.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb_after.xlen}"
        assert abs(bb_after.ylen - exp_y) < TOL, f"Overall Y width: expected {exp_y}, got {bb_after.ylen}"
        assert abs(bb_after.zlen - exp_z) < TOL, f"Overall Z height: expected {exp_z}, got {bb_after.zlen}"
    
        # Check outer footprint ratio roughly (outer_x about twice outer_y per prompt intent)
        ratio = exp_x / exp_y
        assert abs(ratio - 2.0) < 0.2, f"Outer footprint ratio X/Y: expected ~2.0, got {ratio}"
    
        # Translation correctness: bounding box should shift by (tx,ty,tz)
        assert abs(bb_after.xmin - (bb_before.xmin + tx)) < TOL, (
            f"Translation X min: expected {bb_before.xmin + tx}, got {bb_after.xmin}"
        )
        assert abs(bb_after.ymin - (bb_before.ymin + ty)) < TOL, (
            f"Translation Y min: expected {bb_before.ymin + ty}, got {bb_after.ymin}"
        )
        assert abs(bb_after.zmin - (bb_before.zmin + tz)) < TOL, (
            f"Translation Z min: expected {bb_before.zmin + tz}, got {bb_after.zmin}"
        )
    
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces > 0, f"Cylindrical faces: expected >0 due to fillet, got {cyl_faces}"
    
        # Volume sanity (fillet reduces slightly)
        outer_area = outer_x * outer_y
        inner_area = inner_x * inner_y
        exp_vol_nominal = outer_area * base_h + (outer_area - inner_area) * wall_h
        actual_vol = solid_after.Volume()
        rel_err = abs(actual_vol - exp_vol_nominal) / (abs(exp_vol_nominal) + 1e-12)
        assert rel_err < 0.10, f"Volume: expected ~{exp_vol_nominal} (pre-fillet), got {actual_vol}, rel_err={rel_err}"
    
        # Ensure there is an opening (a point within inner rectangle area above base should be outside solid)
        cx = (bb_after.xmin + bb_after.xmax) / 2.0
        cy = (bb_after.ymin + bb_after.ymax) / 2.0
        # Choose Z in the wall region (above base, below top)
        z_test = bb_after.zmin + base_h + wall_h / 2.0
        assert not solid_after.isInside((cx, cy, z_test), tolerance=1e-6), (
            f"Open cavity check: expected center point to be in void, but isInside()=True at z={z_test}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998749/gpt_generated.stl')
