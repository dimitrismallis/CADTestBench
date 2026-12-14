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
        # --- Parameters (units as given; treated as mm in CadQuery) ---
        L = 0.525      # rectangle length (X)
        W = 0.75       # extrusion width (Z, via extrude)
        H = 0.1125     # rectangle height (profile Y)
    
        trap_long = L      # longer base of trapezium
        trap_short = 0.3   # shorter base
        trap_h = H         # height of trapezium (profile Y)
    
        # --- Step 1: Build 2D profile on XY plane (X=length, Y=height) ---
        # Base rectangle: centered in X, from y=0..H
        x0 = -L / 2
        x1 =  L / 2
        y0 = 0.0
        y1 = H
    
        # Trapezium: smaller base attached to rectangle's top long edge at y=H
        xs0 = -trap_short / 2
        xs1 =  trap_short / 2
    
        xl0 = -trap_long / 2
        xl1 =  trap_long / 2
        y2 = H + trap_h
    
        # Single closed polygon for union outline of rectangle + trapezium
        pts = [
            (x0, y0),
            (x1, y0),
            (x1, y1),
            (xs1, y1),
            (xl1, y2),
            (xl0, y2),
            (xs0, y1),
            (x0, y1),
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .lineTo(*pts[5])
            .lineTo(*pts[6])
            .lineTo(*pts[7])
            .close()
        )
    
        # --- Step 2: Extrude by width and translate to center in Z ---
        # Older CQ: no centered= kwarg for extrude.
        result = profile.extrude(W).translate((0, 0, -W / 2))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - (H + trap_h)) < TOL, f"Overall Y height: expected {H+trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - W) < TOL, f"Overall Z width: expected {W}, got {bb.zlen}"
    
        # Centering / placement
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2}"
        assert abs((bb.zmin + bb.zmax) / 2) < TOL, f"Z center: expected 0, got {(bb.zmin + bb.zmax)/2}"
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0, got {bb.ymin}"
        assert abs(bb.ymax - (H + trap_h)) < TOL, f"Y max: expected {H+trap_h}, got {bb.ymax}"
    
        # Volume check: volume = (2D profile area) * extrusion width
        rect_area = L * H
        trap_area = (trap_long + trap_short) / 2.0 * trap_h
        expected_area = rect_area + trap_area
        expected_vol = expected_area * W
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # For a prismatic extrusion of an 8-edge polygon:
        # total faces = 2 caps + 8 side faces = 10, all planar
        assert result.faces().size() == 10, f"Face count: expected 10, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 10, f"Planar face count: expected 10, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Symmetry about X=0 and Z=0 (not about Y)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected ~0, got {com.z}"
    
        # COM Y should lie between 0 and total height; ensure it's plausible (and close to mid-height)
        assert -TOL <= com.y <= (H + trap_h) + TOL, f"Center of mass Y in [0,{H+trap_h}]: expected in-range, got {com.y}"
        assert abs(com.y - (H + trap_h) / 2) < 5e-3, f"Center of mass Y: expected ~{(H+trap_h)/2}, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681760/gpt_generated.stl')
