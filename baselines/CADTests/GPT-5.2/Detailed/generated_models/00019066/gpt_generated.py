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
        # --- Parameters (units as given) ---
        rect_len = 0.345     # along X
        rect_wid = 0.0024    # along Y
        base_thk = 0.0024    # "marginally extruded" thickness in Z (chosen small, same as width)
    
        # Rod dims (as given): 0.00375 x 0.75 x 0.0075
        # Interpret as: rod_dx (X) = 0.00375, rod_dy (Y) = 0.75, rod_h (Z) = 0.0075
        rod_dx = 0.00375
        rod_dy = 0.75
        rod_h = 0.0075
    
        # --- Step 1: Base thin rectangle (centered on origin), marginally extruded ---
        result = cq.Workplane("XY").box(rect_len, rect_wid, base_thk, centered=True)
    
        # --- Step 2: Add rod at one corner of the rectangle, pointing upwards ---
        # Place rod so its bottom face sits on the base top face, and it is located at (+X,+Y) corner.
        # Base top face is at z = +base_thk/2. Corner in XY is (+rect_len/2, +rect_wid/2).
        rod_center = (
            rect_len / 2 - rod_dx / 2,
            rect_wid / 2 - rod_dy / 2,
            base_thk / 2 + rod_h / 2
        )
        rod = cq.Workplane("XY").box(rod_dx, rod_dy, rod_h, centered=True).translate(rod_center)
        result = result.union(rod)
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box expectations:
        # X: base sets overall X (rod is near +X corner but does not exceed base extents)
        exp_x = rect_len
        # Y: rod extends far beyond the base in -Y direction (since rod_dy >> rect_wid),
        # with maximum Y still limited by base (+rect_wid/2) because we tucked rod's +Y edge to the corner.
        exp_y = rod_dy  # overall ylen should be exactly rod_dy given this placement
        # Z: base thickness + rod height stacked
        exp_z = base_thk + rod_h
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Check min/max coordinates match intended placement
        # X extents should remain base-limited: [-rect_len/2, +rect_len/2]
        assert abs(bb.xmin - (-rect_len / 2)) < TOL, f"Xmin: expected {-rect_len/2}, got {bb.xmin}"
        assert abs(bb.xmax - (rect_len / 2)) < TOL, f"Xmax: expected {rect_len/2}, got {bb.xmax}"
    
        # Ymax should be base corner at +rect_wid/2; Ymin should be Ymax - rod_dy
        exp_ymax = rect_wid / 2
        exp_ymin = exp_ymax - rod_dy
        assert abs(bb.ymax - exp_ymax) < TOL, f"Ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.ymin - exp_ymin) < TOL, f"Ymin: expected {exp_ymin}, got {bb.ymin}"
    
        # Zmin should be -base_thk/2, Zmax should be +base_thk/2 + rod_h
        exp_zmin = -base_thk / 2
        exp_zmax = base_thk / 2 + rod_h
        assert abs(bb.zmin - exp_zmin) < TOL, f"Zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"Zmax: expected {exp_zmax}, got {bb.zmax}"
    
        # Solid count: should be a single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base + rod (no overlap except contact face, which is zero volume overlap)
        base_vol = rect_len * rect_wid * base_thk
        rod_vol = rod_dx * rod_dy * rod_h
        exp_vol = base_vol + rod_vol
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) < 1e-9, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Center of mass: should shift toward +X (rod near +X) and toward negative Y (rod extends mostly -Y)
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0, f"COM.x: expected > 0 (rod at +X corner), got {com.x}"
        assert com.y < 0, f"COM.y: expected < 0 (rod extends mostly toward -Y), got {com.y}"
        assert com.z > 0, f"COM.z: expected > 0 (rod sits on top), got {com.z}"
    
        # Face-type sanity: only planar faces (boxes union) => no cylinders
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00019066/gpt_generated.stl')
