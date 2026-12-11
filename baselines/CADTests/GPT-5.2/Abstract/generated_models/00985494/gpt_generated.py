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
        # --- Parameters (mm) ---
        b1 = 60.0   # bottom base width
        b2 = 30.0   # top base width (smaller than bottom)
        h = 25.0    # trapezoid height (in Y direction in sketch)
        L = 40.0    # extrusion length (in +Z)
    
        assert b1 > b2 > 0
        assert h > 0 and L > 0
    
        # --- Step 1: Create a regular trapezium (isosceles trapezoid) sketch on XY ---
        # Place bottom base at y=-h/2 and top base at y=+h/2; symmetric about Y axis (x=0).
        p1 = (-b1 / 2.0, -h / 2.0)
        p2 = ( b1 / 2.0, -h / 2.0)
        p3 = ( b2 / 2.0,  h / 2.0)
        p4 = (-b2 / 2.0,  h / 2.0)
    
        # --- Step 2: Extrude into a prism ---
        result = (
            cq.Workplane("XY")
            .moveTo(*p1).lineTo(*p2).lineTo(*p3).lineTo(*p4).close()
            .extrude(L)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: X spans widest base (b1), Y spans height (h), Z spans extrusion (L)
        assert abs(bb.xlen - b1) < TOL, f"Overall X: expected {b1}, got {bb.xlen}"
        assert abs(bb.ylen - h) < TOL, f"Overall Y: expected {h}, got {bb.ylen}"
        assert abs(bb.zlen - L) < TOL, f"Overall Z: expected {L}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # A trapezoid prism has 6 planar faces: 2 end faces + 4 side faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 6, f"Planar faces: expected 6, got {plane_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Volume = area(trapezoid) * L, where area = (h * (b1 + b2)) / 2
        area = h * (b1 + b2) / 2.0
        expected_vol = area * L
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.002, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.6f})"
    
        # Center of mass:
        # For a trapezoid with parallel sides b1 (at y=-h/2) and b2 (at y=+h/2),
        # centroid y-location (from the b1 side) is: y_from_b1 = h*(b1 + 2*b2)/(3*(b1 + b2))
        # Convert to our coordinate system where b1 lies at y=-h/2:
        y_from_b1 = h * (b1 + 2.0 * b2) / (3.0 * (b1 + b2))
        expected_com_y = (-h / 2.0) + y_from_b1
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"COM X: expected 0, got {com.x}"
        assert abs(com.y - expected_com_y) < TOL, f"COM Y: expected {expected_com_y}, got {com.y}"
        assert abs(com.z - (L / 2.0)) < TOL, f"COM Z: expected {L/2.0}, got {com.z}"
    
        # Sanity: top and bottom faces exist as single planar faces at Z min/max
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00985494/gpt_generated.stl')
