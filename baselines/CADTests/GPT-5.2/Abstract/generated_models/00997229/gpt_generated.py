import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        L = 160.0
        handle_w = 28.0
        thickness = 12.0
    
        d_big = 48.0
        d_small = 42.0
        r_big = d_big / 2.0
        r_small = d_small / 2.0
    
        hole_big = 26.0
        hole_small = 22.0
        r_hole_big = hole_big / 2.0
        r_hole_small = hole_small / 2.0
    
        # Place end circle centers so overall length is exactly L
        x_big = (L / 2.0) - r_big
        x_small = -((L / 2.0) - r_small)
    
        # --- Step 1: 2D outline in a single pending-wire context ---
        # Build rectangle, then add two circles as additional wires using pushPoints.
        outline = (
            cq.Workplane("XY")
            .rect((x_big - x_small), handle_w)
            .pushPoints([(x_big, 0.0)])
            .circle(r_big)
            .pushPoints([(x_small, 0.0)])
            .circle(r_small)
            .combine()
        )
    
        # --- Step 2: Extrude ---
        body = outline.extrude(thickness)
    
        # --- Step 3: Cut holes (different diameters) ---
        body = (
            body.faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_big, 0.0).hole(hole_big)
            .center(x_small - x_big, 0.0).hole(hole_small)
        )
    
        result = body
    
        # --- Final object verification ---
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xlen = (x_big + r_big) - (x_small - r_small)
        expected_ylen = d_big
        expected_zlen = thickness
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
    
        cyl_count = result.faces("%CYLINDER").size()
        assert cyl_count == 4, f"Cylindrical face count: expected 4, got {cyl_count}"
    
        zmid = thickness / 2.0
        assert not solid.isInside((x_big, 0.0, zmid), tolerance=1e-6), (
            "Big-end hole: expected void at hole center, but point is inside solid"
        )
        assert not solid.isInside((x_small, 0.0, zmid), tolerance=1e-6), (
            "Small-end hole: expected void at hole center, but point is inside solid"
        )
        assert solid.isInside((0.0, 0.0, zmid), tolerance=1e-6), (
            "Handle: expected material at (0,0,zmid) but point is not inside solid"
        )
    
        rect_area = (x_big - x_small) * handle_w
        area_lower = rect_area
        area_upper = rect_area + math.pi * r_big**2 + math.pi * r_small**2
        holes_area = math.pi * r_hole_big**2 + math.pi * r_hole_small**2
    
        vol_lower = (area_lower - holes_area) * thickness
        vol_upper = (area_upper - holes_area) * thickness
        v = solid.Volume()
        assert vol_lower * 0.95 <= v <= vol_upper * 1.05, (
            f"Volume bounds: expected between ~{vol_lower:.1f} and ~{vol_upper:.1f}, got {v:.1f}"
        )
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997229/gpt_generated.stl')
