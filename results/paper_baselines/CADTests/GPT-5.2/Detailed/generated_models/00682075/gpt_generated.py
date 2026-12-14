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
        L1 = 0.75
        L2 = 0.75 - 0.25       # 0.50
        L3 = 0.75 - 0.25 * 2   # 0.25
        step_h = 0.5
        extrude_h = 0.25
    
        tx, ty, tz = 0.375, -0.25, -0.020659
    
        # --- Step 1: Create a closed 2D step-profile from 3 connected rectangles ---
        # Interpret "connected rectangles" as a staircase outline with three risers of height 0.5 each:
        # Base spans x:[0,L1], y:[0,0.5]
        # Second step on top spans x:[0,L2], y:[0.5,1.0]
        # Third step on top spans x:[0,L3], y:[1.0,1.5]
        #
        # Outline points (counter-clockwise):
        # (0,0) -> (L1,0) -> (L1,0.5) -> (L2,0.5) -> (L2,1.0) -> (L3,1.0) -> (L3,1.5) -> (0,1.5) -> close
        pts = [
            (0.0, 0.0),
            (L1, 0.0),
            (L1, step_h),
            (L2, step_h),
            (L2, 2 * step_h),
            (L3, 2 * step_h),
            (L3, 3 * step_h),
            (0.0, 3 * step_h),
        ]
    
        pedestal = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_h)
        )
    
        # --- Step 2: Translate to final requested position ---
        result = pedestal.translate((tx, ty, tz))
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions:
        # X: L1
        # Y: 3*step_h = 1.5
        # Z: extrude_h
        assert abs(bb.xlen - L1) < 1e-6, f"Overall X length: expected {L1}, got {bb.xlen}"
        assert abs(bb.ylen - 3 * step_h) < 1e-6, f"Overall Y length: expected {3*step_h}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < 1e-6, f"Overall Z length: expected {extrude_h}, got {bb.zlen}"
    
        # Expected translated min/max extents:
        # Before translate, bounding box is: x:[0,L1], y:[0,1.5], z:[0,0.25]
        # After translate: add (tx,ty,tz)
        assert abs(bb.xmin - (0.0 + tx)) < 1e-6, f"xmin: expected {0.0+tx}, got {bb.xmin}"
        assert abs(bb.xmax - (L1 + tx)) < 1e-6, f"xmax: expected {L1+tx}, got {bb.xmax}"
        assert abs(bb.ymin - (0.0 + ty)) < 1e-6, f"ymin: expected {0.0+ty}, got {bb.ymin}"
        assert abs(bb.ymax - (3*step_h + ty)) < 1e-6, f"ymax: expected {3*step_h+ty}, got {bb.ymax}"
        assert abs(bb.zmin - (0.0 + tz)) < 1e-6, f"zmin: expected {0.0+tz}, got {bb.zmin}"
        assert abs(bb.zmax - (extrude_h + tz)) < 1e-6, f"zmax: expected {extrude_h+tz}, got {bb.zmax}"
    
        # Volume check:
        # Cross-section area = sum of three rectangles areas:
        # bottom: L1*0.5, middle: L2*0.5, top: L3*0.5
        area = step_h * (L1 + L2 + L3)
        expected_vol = area * extrude_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Solid/topology sanity:
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        # For a simple extrude of a non-rectangular polygon: 2 planar faces (top/bottom) + N side faces (planar).
        # Edges count from outline = 8 segments -> 8 side faces.
        assert result.faces("%Plane").size() == 10, f"Planar faces: expected 10 (2 caps + 8 sides), got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Center check (center of bbox should shift by translate):
        cbb = solid.CenterOfBoundBox()
        expected_cbb = cq.Vector(tx + L1/2, ty + (3*step_h)/2, tz + extrude_h/2)
        assert (cbb - expected_cbb).Length < 1e-6, f"CenterOfBoundBox: expected {expected_cbb.toTuple()}, got {cbb.toTuple()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00682075/gpt_generated.stl')
