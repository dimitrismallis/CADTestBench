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
        L = 0.25   # length along X
        W = 0.75   # width along Y
        H = 0.02   # base height along Z (extrudes from Z=0 to Z=H)
    
        cyl_d = 0.07
        cyl_r = cyl_d / 2.0
        cyl_h = 0.04  # cylinder height above the base top
    
        # --- Cylinder placement on one end (near +X) ---
        # Ensure cylinders do not protrude beyond the base in X:
        x_edge_clearance = 0.01  # clearance from the +X edge to the cylinder outer surface
        cyl_x = (L / 2.0) - cyl_r - x_edge_clearance
    
        # Side-by-side along Y
        y_spacing = 0.08   # center-to-center spacing along Y (>= cyl_d)
        cyl_y1 = -y_spacing / 2.0
        cyl_y2 =  y_spacing / 2.0
    
        # --- Step 1: Sketch rectangle on XY and extrude to create the base ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: On top face, sketch two circles on one end and extrude up to form cylinders ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(cyl_x, cyl_y1), (cyl_x, cyl_y2)])
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: X and Y should match base; Z should include cylinder height
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z height: expected {H + cyl_h}, got {bb.zlen}"
    
        # Since extrude starts at Z=0 by default: bottom at 0, top at H + cyl_h
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected {0.0}, got {bb.zmin}"
        assert abs(bb.zmax - (H + cyl_h)) < TOL, f"Z max: expected {H + cyl_h}, got {bb.zmax}"
    
        # Single solid (base fused with cylinders)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base + 2 cylinders
        expected_vol = (L * W * H) + 2.0 * (math.pi * cyl_r**2 * cyl_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Cylindrical faces: two outer cylinder side faces should exist
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, f"Cylindrical faces: expected 2 (two cylinder sides), got {cyl_face_count}"
    
        # Check material exists along cylinder centers at mid-height of cylinders
        z_mid_cyl = H + (cyl_h / 2.0)
        assert solid.isInside((cyl_x, cyl_y1, z_mid_cyl), tolerance=1e-6), (
            f"Inside check failed at cylinder 1 center ({cyl_x},{cyl_y1},{z_mid_cyl})"
        )
        assert solid.isInside((cyl_x, cyl_y2, z_mid_cyl), tolerance=1e-6), (
            f"Inside check failed at cylinder 2 center ({cyl_x},{cyl_y2},{z_mid_cyl})"
        )
    
        # Confirm the cylinders do not protrude past the base boundary in X
        assert bb.xmax <= (L / 2.0) + TOL, f"X max: expected <= {L/2.0}, got {bb.xmax}"
        assert bb.xmin >= (-L / 2.0) - TOL, f"X min: expected >= {-L/2.0}, got {bb.xmin}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00986814/gpt_generated.stl')
