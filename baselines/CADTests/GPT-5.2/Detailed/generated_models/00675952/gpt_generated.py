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
        base_len = 1.49593
        top_len = 0.910569
        trap_h = 0.382114
        x_shift = 0.026423
        width = 0.589754  # extrusion distance (along +Z)
    
        # --- Step 1: Create trapezoid wire in XY plane ---
        # Bottom edge: y=-h/2 with length base_len
        # Top edge:    y=+h/2 with length top_len
        # Symmetric about the Y axis in X, then shift +x_shift in X.
        b = base_len
        t = top_len
        h = trap_h
    
        pts = [
            (-b / 2 + x_shift, -h / 2),  # bottom left
            ( b / 2 + x_shift, -h / 2),  # bottom right
            ( t / 2 + x_shift,  h / 2),  # top right
            (-t / 2 + x_shift,  h / 2),  # top left
        ]
    
        # --- Step 2: Extrude to form prism ---
        result = (
            cq.Workplane("XY")
            .polyline(pts).close()
            .extrude(width, combine=True)  # from z=0 to z=width
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"Overall Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - width) < TOL, f"Overall Z length: expected {width}, got {bb.zlen}"
    
        # Expected centroid of an isosceles trapezoid along its height:
        # distance from the longer base (bottom) toward the top:
        # y_from_bottom = h * (b + 2t) / (3*(b + t))
        # Here, bottom is at y=-h/2, so expected_y = -h/2 + y_from_bottom
        y_from_bottom = h * (b + 2 * t) / (3.0 * (b + t))
        expected_cy = -h / 2.0 + y_from_bottom
    
        c = solid.Center()
        assert abs(c.x - x_shift) < TOL, f"Center X: expected {x_shift}, got {c.x}"
        assert abs(c.y - expected_cy) < TOL, f"Center Y: expected {expected_cy}, got {c.y}"
        assert abs(c.z - width / 2.0) < TOL, f"Center Z: expected {width/2}, got {c.z}"
    
        # Volume check: area(trapezoid) * width.
        trap_area = (base_len + top_len) * trap_h / 2.0
        expected_vol = trap_area * width
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology sanity: single solid, all planar faces, prism should have 6 planar faces
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 6, f"Planar faces: expected 6, got {plane_faces}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # X shift reflected in bounding box
        assert abs(bb.xmax - (x_shift + base_len / 2)) < TOL, (
            f"BB xmax: expected {x_shift + base_len/2}, got {bb.xmax}"
        )
        assert abs(bb.xmin - (x_shift - base_len / 2)) < TOL, (
            f"BB xmin: expected {x_shift - base_len/2}, got {bb.xmin}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00675952/gpt_generated.stl')
