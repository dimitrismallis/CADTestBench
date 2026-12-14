import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 0.46077
        W = 0.75
        H = 0.048077
    
        open_angle = 120.0
        theta = open_angle / 2.0
        th = math.radians(theta)
        s = math.sin(th)
        c = math.cos(th)
    
        # --- Step 1: Create two page solids that only share the hinge *edge* (a single vertical line) ---
        # Page A occupies y in [0, W], page B occupies y in [-W, 0].
        # Both have hinge edge at x=0, y=0, z in [0,H].
        page_posY = cq.Workplane("XY").box(L, W, H, centered=(False, False, False))  # x:[0,L], y:[0,W], z:[0,H]
        page_negY = (
            cq.Workplane("XY")
            .box(L, W, H, centered=(False, False, False))
            .translate((0, -W, 0))  # x:[0,L], y:[-W,0], z:[0,H]
        )
    
        # --- Step 2: Rotate about hinge line (Z axis through origin) to open the book ---
        left_page = page_posY.rotate((0, 0, 0), (0, 0, 1), +theta)
        right_page = page_negY.rotate((0, 0, 0), (0, 0, 1), -theta)
    
        # --- Step 3: Union ---
        result = left_page.union(right_page)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Volume should be exactly two pages (no overlap volume; they touch along an edge only)
        expected_vol = 2.0 * (L * W * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Exactly one solid after union
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Bounding box sanity (not as tight as before, but should match analytic extrema)
        # For page_posY: y in [0,W]; after +θ rotation:
        #   x' = x c - y s in [min=-W s, max=L c]
        #   y' = x s + y c in [min=0, max=L s + W c]
        # For page_negY: y in [-W,0]; after -θ rotation:
        #   x'' = x c + y s in [min=-W s, max=L c]
        #   y'' = -x s + y c in [min=-(L s + W c), max=0]
        exp_xmin = -W * s
        exp_xmax = L * c
        exp_ymin = -(L * s + W * c)
        exp_ymax = +(L * s + W * c)
    
        assert abs(bb.xmin - exp_xmin) < 5 * TOL, f"BB xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < 5 * TOL, f"BB xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - exp_ymin) < 5 * TOL, f"BB ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < 5 * TOL, f"BB ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < 5 * TOL, f"BB zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zlen - H) < 5 * TOL, f"BB zlen: expected {H}, got {bb.zlen}"
    
        # Ensure no planar face with non-trivial area lies on y≈0 (that would indicate face contact instead of edge-only)
        suspect = []
        for f in result.faces("%Plane").vals():
            cbb = f.CenterOfBoundBox()
            if abs(cbb.y) < 5 * TOL and f.Area() > 1e-6:
                suspect.append((cbb.y, f.Area()))
        assert len(suspect) == 0, f"Unexpected planar overlap/contact face near y=0: {suspect}"
    
        # Hinge edge: exactly one vertical edge at (x≈0,y≈0) spanning full thickness H
        hinge_edges = []
        for e in result.edges("|Z").vals():
            ebb = e.BoundingBox()
            ex = 0.5 * (ebb.xmin + ebb.xmax)
            ey = 0.5 * (ebb.ymin + ebb.ymax)
            if abs(ex) < 5 * TOL and abs(ey) < 5 * TOL and abs(ebb.zlen - H) < 5 * TOL:
                hinge_edges.append((ex, ey, ebb.zlen))
        assert len(hinge_edges) == 1, (
            f"Hinge vertical edge: expected 1 at x≈0,y≈0,zlen≈{H}; got {len(hinge_edges)} edges={hinge_edges}"
        )
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681053/gpt_generated.stl')
