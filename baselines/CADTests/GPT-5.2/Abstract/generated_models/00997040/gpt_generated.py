import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        W = 20.0                 # rectangle width
        H = W / 20.0             # thin rectangle height (~1/20 width)
        S1 = W / 2.0             # first square side (~1/2 width)
        S2 = S1 * 0.85           # second square side (just smaller than S1)
        depth = 20.0 * W         # extrusion depth (~20x width)
    
        # --- Step 1: Define key 2D points matching the described constraints ---
        # Rectangle corners (centered on X, sitting on y=0):
        A = (-W/2, 0.0)          # bottom-left
        B = ( W/2, 0.0)          # bottom-right
        C = ( W/2, H)            # top-right (square1 bottom-right)
        D = (-W/2, H)            # top-left
    
        # Square1: bottom-right at C, bottom-left on x=0
        E = (0.0, H)             # square1 bottom-left
        F = (W/2, H + S1)        # square1 top-right
        # square1 top-left is (0, H+S1) but not needed as a polygon vertex for the outer boundary
    
        # Square2: bottom-right at F
        G = (F[0] - S2, F[1])        # square2 bottom-left
        J = (F[0] - S2, F[1] + S2)   # square2 top-left
        I = (F[0], F[1] + S2)        # square2 top-right
    
        # --- Step 2: Sketch a closed outer boundary that is the union outline ---
        # Key fix: follow the rectangle top edge from x=0 to x=-W/2 (avoid diagonal that removed area).
        profile = (
            cq.Workplane("XY")
            .moveTo(*A)
            .lineTo(*B)
            .lineTo(*C)
            .lineTo(*F)
            .lineTo(*I)
            .lineTo(*J)
            .lineTo(*G)
            .lineTo(*E)
            .lineTo(*D)     # horizontal from (0,H) to (-W/2,H)
            .lineTo(*A)     # vertical down to (-W/2,0)
            .close()
        )
    
        # --- Step 3: Extrude to depth ---
        result = profile.extrude(depth)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box expectations
        exp_x = W
        exp_y = H + S1 + S2
        exp_z = depth
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Volume expectation (no area overlaps, only shared edges/points)
        A_rect = W * H
        A_sq1 = S1 * S1
        A_sq2 = S2 * S2
        exp_area = A_rect + A_sq1 + A_sq2
        exp_vol = exp_area * depth
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-6, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Extrusion: exactly two faces parallel to XY plane
        assert result.faces("|Z").size() == 2, f"Faces parallel to XY (|Z): expected 2, got {result.faces('|Z').size()}"
    
        # Z extents
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - depth) < TOL, f"Z max: expected {depth}, got {bb.zmax}"
    
        # Center checks (X symmetry and Z midpoint)
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected ~0, got {c.x}"
        assert abs(c.z - depth / 2.0) < TOL, f"Center Z: expected {depth/2.0}, got {c.z}"
    
        # Y centroid (area-weighted average)
        y_rect = H / 2.0
        y_sq1 = H + S1 / 2.0
        y_sq2 = (H + S1) + S2 / 2.0
        ybar = (A_rect * y_rect + A_sq1 * y_sq1 + A_sq2 * y_sq2) / exp_area
        assert abs(c.y - ybar) < 5e-2, f"Center Y: expected {ybar}, got {c.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997040/gpt_generated.stl')
