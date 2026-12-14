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
        # --- Parameters (units as given by prompt) ---
        L = 0.375     # overall length (X extent)
        W = 0.11438   # overall width  (Y extent)
        H = 0.75      # extrusion height (Z)
    
        # --- Step 1: Create rhombus wire on XY plane (symmetric about origin) ---
        pts = [
            ( L/2.0, 0.0),
            ( 0.0,   W/2.0),
            (-L/2.0, 0.0),
            ( 0.0,  -W/2.0),
        ]
    
        # --- Step 2: Make a face from the closed polyline and extrude to height H ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(H)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Check placement: centered in X/Y; base at Z=0 (extrude from XY plane upwards)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Topology sanity checks: extruded quadrilateral prism
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6 (top/bottom + 4 sides), got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12 (4 top + 4 bottom + 4 vertical), got {result.edges().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Volume check: area(rhombus) * height, where area = (L*W)/2 for diagonals L and W
        area = (L * W) / 2.0
        expected_vol = area * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-6, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass should be at (0,0,H/2)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL and abs(com.y - 0.0) < TOL, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - H/2.0) < TOL, f"COM Z: expected {H/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00038438/gpt_generated.stl')
