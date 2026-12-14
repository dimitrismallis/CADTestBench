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
        L = 1.5
        W = 0.83721
        H = 0.07849
    
        # --- Step 1: Create rectangular prism with base on XY plane and centered in X/Y ---
        # centered=(True, True, False) -> centered in X and Y, but starts at Z=0 and goes up to Z=H
        result = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # Placement: centered on origin in XY, base on Z=0
        assert abs(bb.xmin + L/2) < TOL and abs(bb.xmax - L/2) < TOL, (
            f"X extents: expected [{-L/2}, {L/2}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + W/2) < TOL and abs(bb.ymax - W/2) < TOL, (
            f"Y extents: expected [{-W/2}, {W/2}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - H) < TOL, (
            f"Z extents: expected [0, {H}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # Topology checks: one solid, 6 planar faces, no cylindrical faces
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check
        expected_vol = L * W * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Center of mass should be at (0,0,H/2)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL and abs(com.y - 0.0) < TOL and abs(com.z - H/2) < TOL, (
            f"Center of mass: expected (0,0,{H/2}), got ({com.x},{com.y},{com.z})"
        )
    
        # Sanity: point just above base center should be inside; point below base should be outside
        assert solid.isInside((0, 0, H * 0.5), tolerance=1e-8), "Containment: expected point inside solid, but it was outside"
        assert not solid.isInside((0, 0, -H * 0.1), tolerance=1e-8), "Containment: expected point outside solid, but it was inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00009863/gpt_generated.stl')
