import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.5
        W = 0.52105
        H = 0.15789
    
        dia = 1.701232
        r = dia / 2.0
    
        # --- Step 1: Base rectangular prism (centered) ---
        result = cq.Workplane("XY").box(L, W, H, centered=(True, True, True))
    
        # --- Step 2: Semi-circle cut through the length from one long face ---
        # Use the +X face (YZ plane). Semicircle has diameter along Z=0, arc into +Z.
        # Given r >> W,H, this will remove the entire top half (Z>0) of the prism.
        result = (
            result.faces(">X")
            .workplane(centerOption="CenterOfMass")
            .moveTo(-r, 0)
            .threePointArc((0, r), (r, 0))
            .lineTo(-r, 0)
            .close()
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # X and Y extents unchanged; Z extent is reduced to half-height due to the oversized semi-circle cut
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
    
        expected_zmin = -H / 2.0
        expected_zmax = 0.0
        expected_zlen = H / 2.0
        assert abs(bb.zmin - expected_zmin) < TOL, f"Overall Z min: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"Overall Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z height: expected {expected_zlen}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume: remaining is half the prism volume
        expected_vol = L * W * (H / 2.0)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Cut presence via isInside checks
        p_below = (0.0, 0.0, -H / 4.0)
        p_above = (0.0, 0.0, +H / 4.0)
        assert solid.isInside(p_below, tolerance=1e-6), (
            f"Containment: expected point {p_below} to be inside, but it is outside"
        )
        assert not solid.isInside(p_above, tolerance=1e-6), (
            f"Containment: expected point {p_above} to be outside due to cut, but it is inside"
        )
    
        # Center of mass should be centered in X and Y, but at z = -H/4 for the remaining half-block
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z - (-H / 4.0)) < 5 * TOL, f"Center of mass Z: expected ~{-H/4.0}, got {com.z}"
    
        # There should still be 2 planar end faces perpendicular to X
        end_faces = result.faces("#X").size()
        assert end_faces == 2, f"End faces (#X): expected 2, got {end_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00006892/gpt_generated.stl')
