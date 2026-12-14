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
        width = 0.75
        diameter = 0.249945
        radius = diameter / 2.0
        z_offset = 0.125404
    
        # --- Step 1: Base cylinder (axis along Y, height=width) ---
        cyl1 = cq.Workplane("XY").cylinder(width, radius, direct=(0, 1, 0))
    
        # --- Step 2: Second cylinder, same size, shifted along Z ---
        cyl2 = cq.Workplane("XY").cylinder(width, radius, direct=(0, 1, 0)).translate((0, 0, z_offset))
    
        # --- Step 3: Subtract to make crescent ---
        crescent = cyl1.cut(cyl2)
    
        # --- Step 4: Translate by half-width in negative Y direction ---
        result = crescent.translate((0, -width / 2.0, 0))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Expected bounding box:
        # X extent: full diameter (still reaches x=±r at some z where not cut)
        # Y extent: full width, shifted to [-width, 0]
        # Z extent: for remaining region of circle difference with +Z-shifted cutter,
        # the kept extreme tends to be [d-r, +r], with length 2r-d.
        expected_xlen = diameter
        expected_ylen = width
        expected_zmin = z_offset - radius
        expected_zmax = radius
        expected_zlen = expected_zmax - expected_zmin  # = 2r - d
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"BB xlen: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"BB ylen: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"BB zlen: expected {expected_zlen}, got {bb.zlen}"
    
        assert abs(bb.ymin - (-width)) < TOL, f"BB ymin: expected {-width}, got {bb.ymin}"
        assert abs(bb.ymax - 0.0) < TOL, f"BB ymax: expected 0.0, got {bb.ymax}"
        assert abs(bb.xmin - (-radius)) < TOL, f"BB xmin: expected {-radius}, got {bb.xmin}"
        assert abs(bb.xmax - ( radius)) < TOL, f"BB xmax: expected {radius}, got {bb.xmax}"
    
        assert abs(bb.zmin - expected_zmin) < TOL, f"BB zmin: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"BB zmax: expected {expected_zmax}, got {bb.zmax}"
    
        # Cylindrical faces should exist (outer cylinder + inner cut cylinder remnants)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 2, f"Cylindrical faces: expected at least 2, got {cyl_face_count}"
    
        # Volume check: volume = V(cyl1) - V(intersection(cyl1, cyl2))
        r = radius
        d = z_offset
        V_cyl = math.pi * r * r * width
    
        assert d <= 2 * r + 1e-12, f"Precondition: expected z_offset <= 2r, got z_offset={d}, 2r={2*r}"
        overlap_area = 2.0 * r * r * math.acos(d / (2.0 * r)) - 0.5 * d * math.sqrt(max(0.0, 4.0 * r * r - d * d))
        V_intersection = overlap_area * width
        expected_vol = V_cyl - V_intersection
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Y translation: bounding box should be exactly [-width, 0]
        y_center_bb = (bb.ymin + bb.ymax) / 2.0
        assert abs(y_center_bb - (-width / 2.0)) < TOL, f"BB center Y: expected {-width/2.0}, got {y_center_bb}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00673733/gpt_generated.stl')
