import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        bottom_base = 60.0   # width at y = -h/2
        top_base = 30.0      # width at y = +h/2
        trap_height = 20.0   # trapezoid height in Y direction
        extrude_h = 40.0     # prism height in Z direction
    
        # --- Step 1: Trapezoid sketch on XY plane (isosceles, centered in X; vertically spans [-h/2, +h/2]) ---
        yb = -trap_height / 2.0
        yt = +trap_height / 2.0
        pts = [
            (-bottom_base / 2.0, yb),
            ( bottom_base / 2.0, yb),
            ( top_base / 2.0,    yt),
            (-top_base / 2.0,    yt),
        ]
    
        # --- Step 2: Extrude to create trapezoidal prism, then center it in Z about 0 ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_h)                 # from z=0 to z=extrude_h
            .translate((0, 0, -extrude_h / 2))  # center in Z about 0
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - bottom_base) < TOL, f"X size: expected {bottom_base}, got {bb.xlen}"
        assert abs(bb.ylen - trap_height) < TOL, f"Y size: expected {trap_height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Z size: expected {extrude_h}, got {bb.zlen}"
    
        # Centroid checks:
        # X should be centered (isosceles trapezoid), Z centered by translation.
        # Y centroid is not 0 when top_base != bottom_base.
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.z) < TOL, f"Center Z: expected 0, got {c.z}"
    
        # Theoretical Y centroid for an isosceles trapezoid:
        # Let bottom base = b, top base = a, height = h.
        # Distance from bottom base to centroid: ybar_from_bottom = h*(b + 2a)/(3*(a + b))
        # Our coordinate system has bottom base at y=-h/2, so:
        # expected_center_y = -h/2 + ybar_from_bottom
        a = top_base
        b = bottom_base
        h = trap_height
        ybar_from_bottom = h * (b + 2 * a) / (3 * (a + b))
        expected_center_y = -h / 2.0 + ybar_from_bottom
        assert abs(c.y - expected_center_y) < TOL, (
            f"Center Y: expected {expected_center_y}, got {c.y}"
        )
    
        # Topology checks: trapezoid prism should have 6 planar faces, no cylinders
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 6, f"Planar face count: expected 6, got {plane_faces}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Volume check: V = area_trapezoid * extrude_h, area = (a+b)/2 * h
        area_trap = (a + b) * 0.5 * h
        expected_vol = area_trap * extrude_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # One solid sanity check
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00675952/gpt_generated.stl')
