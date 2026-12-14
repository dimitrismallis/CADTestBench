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
        # --- Parameters ---
        # Hexagon defined by circumscribed circle diameter (distance across vertices)
        hex_circ_d = 40.0
        hex_R = hex_circ_d / 2.0  # circumradius
        hex_h = 20.0
    
        # Cylinder slightly smaller than hexagon: must fit inside the hex top face.
        # The maximum circle that fits inside a regular hex has radius = inradius = R*cos(pi/6).
        hex_inr = hex_R * math.cos(math.pi / 6.0)
        cyl_r = hex_inr - 1.0  # "slightly smaller"
        cyl_h = hex_h / 2.0
    
        assert cyl_r > 0, "Cylinder radius must be positive; adjust dimensions."
    
        # --- Step 1: Hexagon profile ---
        # Use polygon(nSides, diameter) where diameter is the circumscribed circle diameter.
        # --- Step 2: Extrude hexagon to a prism ---
        result = cq.Workplane("XY").polygon(6, hex_circ_d).extrude(hex_h)
    
        # --- Step 3: Cylinder on top, extruded to half the hex height ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r)
            .extrude(cyl_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        # Hex prism is centered about origin in X/Y (polygon centered), and extrude makes Z from 0..hex_h by default? (No: extrude goes +Z from sketch plane)
        # polygon created on XY at z=0, extrude +Z => base at z=0, top at z=hex_h; cylinder adds to z=hex_h+cyl_h.
        expected_zmin = 0.0
        expected_zmax = hex_h + cyl_h
        assert abs(bb.zmin - expected_zmin) < TOL, f"Z min: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zlen - (hex_h + cyl_h)) < TOL, f"Overall Z length: expected {hex_h + cyl_h}, got {bb.zlen}"
    
        # Across-flats for a regular hexagon = 2*inradius = sqrt(3)*R
        expected_ylen = 2.0 * hex_inr
        expected_xlen = 2.0 * hex_R
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
    
        # Volume check: hex prism volume + cylinder volume
        # Regular hex area = (3*sqrt(3)/2) * a^2, with side a = R for regular hex (circumradius equals side length)
        hex_area = (3.0 * math.sqrt(3.0) / 2.0) * (hex_R ** 2)
        expected_vol = hex_area * hex_h + (math.pi * cyl_r**2 * cyl_h)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Topology sanity:
        # - At least 1 cylindrical face for the boss side.
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1 (boss side), got {cyl_faces}"
    
        # - Planar faces should include: bottom hex, 6 side faces (planar), top annular-ish face around boss,
        #   and top of boss. Total planar faces expected = 6 (sides) + 1 (bottom) + 1 (top of boss) + 1 (remaining top ring) = 9.
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 9, f"Planar faces: expected 9, got {planar_faces}"
    
        # Check center-of-mass is on Z axis (symmetry in X/Y) within tolerance
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected ~0, got {com.y}"
    
        # Check a point along cylinder side is inside the solid near the boss mid-height
        # pick point at radius ~cyl_r*0.8, z at hex_h + cyl_h/2
        test_pt = (cyl_r * 0.8, 0.0, hex_h + cyl_h * 0.5)
        assert solid.isInside(test_pt, tolerance=1e-6), f"Containment: expected point {test_pt} inside solid, but it was outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00980651/gpt_generated.stl')
