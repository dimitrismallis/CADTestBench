import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        D_big = 0.485133
        D_small = 0.157385
        total_len = 0.993343
        width = 0.243343  # extrusion in +Z
    
        R = D_big / 2.0
        r = D_small / 2.0
    
        center_dist = total_len - (R + r)
    
        # Centers along X, symmetric about origin
        x_big = -center_dist / 2.0
        x_small = center_dist / 2.0
    
        # --- Step 1: Create two 2D circle wires on XY plane at the desired locations ---
        # Use two separate circle wires in the same pending-wire set, then take their convex hull.
        wp2d = (
            cq.Workplane("XY")
            .center(x_big, 0.0).circle(R)
            .center(x_small - x_big, 0.0).circle(r)  # move relative so second is at x_small
            .hull()
        )
    
        # --- Step 2: Extrude to create 3D solid ---
        result = wp2d.extrude(width)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = total_len
        expected_y = 2.0 * max(R, r)
        expected_z = width
    
        assert abs(bb.xlen - expected_x) < 5 * TOL, f"X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 5 * TOL, f"Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < 5 * TOL, f"Z length: expected {expected_z}, got {bb.zlen}"
    
        assert abs(bb.ymin + bb.ymax) < 5 * TOL, (
            f"Y centered: expected symmetric about Y=0, got ymin={bb.ymin}, ymax={bb.ymax}"
        )
        assert abs(bb.zmin - 0.0) < 5 * TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - width) < 5 * TOL, f"Z max: expected {width}, got {bb.zmax}"
    
        # Analytic hull area check (2D), inferred from volume/width
        d = center_dist
        assert d >= abs(R - r) - 1e-9, f"Geometry precondition: expected d >= |R-r|, got d={d}, |R-r|={abs(R-r)}"
        L = math.sqrt(max(0.0, d * d - (R - r) * (R - r)))
        expected_area = math.pi * (R**2 + r**2) + 2.0 * (R + r) * L
    
        actual_vol = solid.Volume()
        actual_area = actual_vol / width
        assert abs(actual_area - expected_area) / expected_area < 0.02, (
            f"Cross-section area: expected ~{expected_area}, got {actual_area}"
        )
    
        # Face counts/types
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces("|Z").size() == 2, f"Top/bottom planar faces (|Z): expected 2, got {result.faces('|Z').size()}"
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical side faces: expected 2 (one per arc), got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() == 4, (
            f"Total planar faces: expected 4 (top,bottom,2 tangents), got {result.faces('%Plane').size()}"
        )
    
        assert solid.isInside((0, 0, width / 2), tolerance=1e-6), (
            "Containment: expected mid point inside solid, but it was outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00037276/gpt_generated.stl')
