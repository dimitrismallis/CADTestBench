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
        bottom_len = 0.495408
        top_len    = 0.148743
        trap_h     = 0.233091
        width_z    = 0.744939  # extrusion distance (prism width)
    
        # --- Step 1: Create centered isosceles trapezoid wire on XY plane ---
        # Geometry placement (bounding-box centered):
        # bottom base at y=-h/2, top base at y=+h/2, centered about X=0
        xB = bottom_len / 2.0
        xT = top_len / 2.0
        yB = -trap_h / 2.0
        yT =  trap_h / 2.0
    
        pts = [(-xB, yB), (xB, yB), (xT, yT), (-xT, yT)]
    
        # --- Step 2: Extrude to prism width, then center in Z by translation ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(width_z)              # extrudes from z=0 to z=+width_z
            .translate((0, 0, -width_z/2)) # center about z=0
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - bottom_len) < TOL, f"X length: expected {bottom_len}, got {bb.xlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - width_z) < TOL, f"Z length: expected {width_z}, got {bb.zlen}"
    
        # Bounding-box centering checks (true "centered" requirement)
        assert abs(bb.xmin + bb.xmax) < 1e-9, f"BB center X: expected symmetric about 0, got xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < 1e-9, f"BB center Y: expected symmetric about 0, got ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmin + bb.zmax) < 1e-9, f"BB center Z: expected symmetric about 0, got zmin={bb.zmin}, zmax={bb.zmax}"
    
        # Centroid checks:
        # - X and Z must be 0 by symmetry/centering.
        # - Y centroid is not 0 for an asymmetric trapezoid; compute expected value.
        c = solid.Center()
        assert abs(c.x) < 1e-9, f"Centroid X: expected ~0, got {c.x}"
        assert abs(c.z) < 1e-9, f"Centroid Z: expected ~0, got {c.z}"
    
        # Trapezoid centroid from bottom base along +Y:
        # y_from_bottom = h * (2*top + bottom) / (3*(top + bottom))
        # Convert to our coordinate system where bottom is at y=-h/2:
        y_from_bottom = trap_h * (2.0 * top_len + bottom_len) / (3.0 * (top_len + bottom_len))
        expected_cy = yB + y_from_bottom
        assert abs(c.y - expected_cy) < 1e-9, f"Centroid Y: expected {expected_cy}, got {c.y}"
    
        # Volume check: area(trapezoid) * width
        trap_area = (top_len + bottom_len) * 0.5 * trap_h
        expected_vol = trap_area * width_z
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-8, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks for an extruded quadrilateral prism
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
    
        # End faces at extreme Z
        assert result.faces(">Z").size() == 1, f"Top (+Z) face selection: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom (-Z) face selection: expected 1, got {result.faces('<Z').size()}"
    
        # End face areas equal to profile area
        top_face_area = result.faces(">Z").val().Area()
        bot_face_area = result.faces("<Z").val().Area()
        assert abs(top_face_area - trap_area) < 1e-8, f"End face area (+Z): expected {trap_area}, got {top_face_area}"
        assert abs(bot_face_area - trap_area) < 1e-8, f"End face area (-Z): expected {trap_area}, got {bot_face_area}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00985494/gpt_generated.stl')
