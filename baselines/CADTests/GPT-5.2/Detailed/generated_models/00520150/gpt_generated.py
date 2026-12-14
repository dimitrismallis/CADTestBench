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
        # --- Parameters (units as provided; treated as mm by CadQuery) ---
        L = 0.75
        W = 0.75
        H = 0.1875
    
        # Define an "L" as a square with the top-right quarter removed.
        # This implies leg thickness t = L/2.
        t = L / 2.0  # 0.375
    
        # --- Step 1: Create 2D L-shaped profile as a single closed wire ---
        # Coordinates are in the XY plane, centered on origin overall.
        # Outer bounds: x,y in [-L/2, +L/2]
        # Removed region: x,y in [0, +L/2] (top-right quadrant) but only up to t (=L/2).
        x0, x1 = -L / 2.0, L / 2.0
        y0, y1 = -W / 2.0, W / 2.0
    
        # L boundary (counter-clockwise), starting at bottom-left corner:
        pts = [
            (x0, y0),   # bottom-left
            (x1, y0),   # bottom-right
            (x1, 0.0),  # up to inner corner on right edge
            (0.0, 0.0), # left to inner corner
            (0.0, y1),  # up to top edge
            (x0, y1),   # left to top-left
        ]
    
        profile = cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 2: Extrude to height ---
        result = profile.extrude(H)
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z: expected {H}, got {bb.zlen}"
    
        # Z extents: default extrude is from z=0 to z=H
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Only planar faces (no rounds/holes)
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Face count: top+bottom (2) + one side face per profile edge (6)?? -> careful:
        # The L boundary here has 6 segments, so expected faces = 2 + 6 = 8.
        n_faces = result.faces().size()
        assert n_faces == 8, f"Face count: expected 8, got {n_faces}"
    
        # Planar face count should equal total face count
        n_planar = result.faces("%Plane").size()
        assert n_planar == n_faces, f"Planar faces: expected {n_faces}, got {n_planar}"
    
        # Volume check: outer square minus removed quarter, times height.
        expected_area = (L * W) - (t * t)
        expected_vol = expected_area * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-8, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass check for square centered at origin with removed region [0..L/2]x[0..W/2]:
        expected_com_xy = -L / 12.0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - expected_com_xy) < 1e-8, f"COM X: expected {expected_com_xy}, got {com.x}"
        assert abs(com.y - expected_com_xy) < 1e-8, f"COM Y: expected {expected_com_xy}, got {com.y}"
        assert abs(com.z - (H / 2.0)) < 1e-8, f"COM Z: expected {H/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520150/gpt_generated.stl')
