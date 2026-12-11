import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        square_side = 40.0
    
        tab_w = 6.0                 # tab width (extends out from square edge)
        tab_h = 2.0 * tab_w         # height is twice width
    
        depth = 4.0                 # "small depth" extrusion thickness
    
        # --- Step 1: Build a closed top profile (single outer wire) ---
        # The resulting outline is the union of:
        # - square: x in [-S/2, +S/2], y in [-S/2, +S/2]
        # - left tab:  x in [-(S/2+W), -S/2], y in [-H/2, +H/2]
        # - right tab: x in [ +S/2, +(S/2+W)], y in [-H/2, +H/2]
        S = square_side
        W = tab_w
        H = tab_h
    
        xL0, xL1 = -(S / 2 + W), -(S / 2)
        xR0, xR1 = +(S / 2), +(S / 2 + W)
        yS0, yS1 = -(S / 2), +(S / 2)
        yT0, yT1 = -(H / 2), +(H / 2)
    
        # Walk the perimeter CCW starting at top-left of square.
        outline = (
            cq.Workplane("XY")
            .moveTo(xL1, yS1)          # (-S/2, +S/2)
            .lineTo(xR0, yS1)          # (+S/2, +S/2)
            .lineTo(xR0, yT1)          # down to top of right tab band
            .lineTo(xR1, yT1)          # out to right tab outer edge
            .lineTo(xR1, yT0)          # down tab
            .lineTo(xR0, yT0)          # back to square edge
            .lineTo(xR0, yS0)          # down to (+S/2, -S/2)
            .lineTo(xL1, yS0)          # left to (-S/2, -S/2)
            .lineTo(xL1, yT0)          # up to bottom of left tab band
            .lineTo(xL0, yT0)          # out to left tab outer edge
            .lineTo(xL0, yT1)          # up tab
            .lineTo(xL1, yT1)          # back to square edge
            .close()
        )
    
        # --- Step 2: Extrude to final solid ---
        result = outline.extrude(depth)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = S + 2 * W
        expected_y = S
        expected_z = depth
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Centered on origin in X/Y; extrude from XY plane so Z goes [0, depth]
        c = solid.Center()
        assert abs(c.x - 0.0) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y - 0.0) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z - (depth / 2)) < TOL, f"Center Z: expected {depth/2}, got {c.z}"
    
        # Volume = (area of square + area of two tabs) * depth
        area_2d = (S * S) + 2.0 * (W * H)
        expected_vol = area_2d * depth
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face expectations for a straight extrusion of a single closed wire:
        # - 2 planar faces parallel to XY (+Z and -Z normals): top and bottom
        # - Side faces are vertical planar faces
        assert result.faces("|Z").size() == 2, (
            f"Faces parallel to XY (|Z): expected 2 (top+bottom), got {result.faces('|Z').size()}"
        )
        assert result.faces("%Plane").size() == 14, (
            f"Planar face count: expected 14 (2 caps + 12 sides), got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Symmetry: should be symmetric about YZ (x=0) and XZ (y=0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        # Sanity: one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997065/gpt_generated.stl')
