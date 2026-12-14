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
        base_len = 0.3
        top_len = 0.225
        trap_h = 0.1875
        extrude_len = 0.75
    
        # --- Step 1: Create centered isosceles trapezium sketch on XY ---
        # Bottom base at y=-trap_h/2, top base at y=+trap_h/2, symmetric about X=0.
        b2 = base_len / 2.0
        t2 = top_len / 2.0
        h2 = trap_h / 2.0
    
        pts = [(-b2, -h2), (b2, -h2), (t2, h2), (-t2, h2)]
    
        # --- Step 2: Extrude to form trapezoidal prism along +Z ---
        result = cq.Workplane("XY").polyline(pts).close().extrude(extrude_len)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - base_len) < TOL, f"BB X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"BB Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_len) < TOL, f"BB Z length: expected {extrude_len}, got {bb.zlen}"
    
        # Profile is centered in X and Y by construction; extrude from z=0..extrude_len
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"BB Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_len) < TOL, f"BB Z max: expected {extrude_len}, got {bb.zmax}"
    
        # Volume check: area(trapezium) * length
        trap_area = (base_len + top_len) * trap_h / 2.0
        expected_vol = trap_area * extrude_len
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face topology: 6 planar faces, no cylindrical faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 6, f"Planar faces: expected 6, got {planar_faces}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # End face areas should equal trapezium area
        top_face = result.faces(">Z").val()
        bot_face = result.faces("<Z").val()
        assert abs(top_face.Area() - trap_area) < 1e-6, f"Top face area: expected {trap_area}, got {top_face.Area()}"
        assert abs(bot_face.Area() - trap_area) < 1e-6, f"Bottom face area: expected {trap_area}, got {bot_face.Area()}"
    
        # Center of mass:
        # For a trapezoid with parallel sides a (top) and b (bottom), height h,
        # centroid measured from the bottom base is: y_from_bottom = h * (b + 2a) / (3*(a+b)).
        # Our bottom base lies at y=-h/2, so centroid in our coords:
        # y_centroid = -h/2 + y_from_bottom.
        y_from_bottom = trap_h * (base_len + 2.0 * top_len) / (3.0 * (base_len + top_len))
        expected_com_y = -trap_h / 2.0 + y_from_bottom
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y - expected_com_y) < TOL, f"Center of mass Y: expected {expected_com_y}, got {com.y}"
        assert abs(com.z - extrude_len / 2.0) < TOL, f"Center of mass Z: expected {extrude_len/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998283/gpt_generated.stl')
