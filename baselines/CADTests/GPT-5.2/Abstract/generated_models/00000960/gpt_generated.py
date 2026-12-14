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
        # --- Parameters ---
        L1, W1, H1 = 80.0, 50.0, 20.0          # main rectangle prism
        L2, W2, H2 = 30.0, 30.0, 10.0          # smaller rectangle prism
    
        # Placement logic:
        # Main box centered at origin -> extents: X ±L1/2, Y ±W1/2, Z ±H1/2
        # Smaller box should connect to right face (X=+L1/2), and start halfway up the main box:
        # "starting halfway up" interpreted as its bottom at Z=0 (mid-plane of main box).
        # So smaller box Z extents: 0 .. H2, center at z=H2/2.
        x2c = (L1 / 2.0) + (L2 / 2.0)   # left face at +L1/2
        y2c = 0.0                       # centered in Y for simplicity
        z2c = (0.0 + H2) / 2.0          # bottom at Z=0
    
        # --- Step 1: Create main rectangular prism ---
        main = cq.Workplane("XY").box(L1, W1, H1, centered=True)
    
        # --- Step 2: Create smaller rectangular prism and union it to the main body ---
        small = cq.Workplane("XY").center(x2c, y2c).workplane(offset=z2c).box(L2, W2, H2, centered=True)
        result = main.union(small)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box expectations
        exp_xlen = L1 + L2
        exp_ylen = max(W1, W2)
        exp_zmin = -H1 / 2.0
        exp_zmax = max(H1 / 2.0, H2)  # small top at H2, main top at H1/2
        exp_zlen = exp_zmax - exp_zmin
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
        assert abs(bb.xmin - (-L1/2.0)) < TOL, f"BB xmin: expected {-L1/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - (L1/2.0 + L2)) < TOL, f"BB xmax: expected {L1/2.0 + L2}, got {bb.xmax}"
        assert abs(bb.zmin - exp_zmin) < TOL, f"BB zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"BB zmax: expected {exp_zmax}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume expectations (they should not overlap; they touch at a face only)
        exp_vol = (L1 * W1 * H1) + (L2 * W2 * H2)
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-6, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Face count: union of two boxes sharing one full face -> 6 + 6 - 2 = 10 faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar faces: expected 10 (two boxes fused at one face), got {plane_faces}"
    
        # Connectivity / placement: points that should be inside/outside
        # Inside main near right face, mid-height:
        assert solid.isInside((L1/2.0 - 0.1, 0, 0), tolerance=1e-6), "Point should be inside main body but is not"
        # Inside small near its far right:
        assert solid.isInside((L1/2.0 + L2 - 0.1, 0, H2 - 0.1), tolerance=1e-6), "Point should be inside small body but is not"
        # Outside just above small top:
        assert not solid.isInside((L1/2.0 + L2/2.0, 0, H2 + 0.5), tolerance=1e-6), "Point should be outside above small top but is inside"
        # Outside on left of main:
        assert not solid.isInside((-L1/2.0 - 0.5, 0, 0), tolerance=1e-6), "Point should be outside left of main but is inside"
    
        # Check that the small starts halfway up: at the connection plane x=+L1/2, z just above 0 should be inside (in small)
        assert solid.isInside((L1/2.0 + 0.1, 0, 0.1), tolerance=1e-6), "Small should exist starting at Z=0 but point near Z=0 is not inside"
        # But just below Z=0 at same x should be outside (since small bottom is Z=0 and main ends at x<=L1/2)
        assert not solid.isInside((L1/2.0 + 0.1, 0, -0.1), tolerance=1e-6), "Point below Z=0 to the right of main should be outside but is inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00000960/gpt_generated.stl')
