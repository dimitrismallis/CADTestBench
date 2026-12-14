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
        h = 1.23718
        r = 0.27226
    
        # --- Step 1: Create cylinder (axis along +Z), centered at origin ---
        result = cq.Workplane("XY").cylinder(h, r)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions: diameter x diameter x height
        assert abs(bb.xlen - 2 * r) < TOL, f"X length: expected {2*r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * r) < TOL, f"Y length: expected {2*r}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Z length: expected {h}, got {bb.zlen}"
    
        # Bounding box extents (centered at origin)
        assert abs(bb.xmin + r) < TOL and abs(bb.xmax - r) < TOL, (
            f"X extents: expected [{-r}, {r}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + r) < TOL and abs(bb.ymax - r) < TOL, (
            f"Y extents: expected [{-r}, {r}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin + h/2) < TOL and abs(bb.zmax - h/2) < TOL, (
            f"Z extents: expected [{-h/2}, {h/2}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face topology: 2 planar caps + 1 cylindrical side
        n_cyl = result.faces("%Cylinder").size()
        n_plane = result.faces("%Plane").size()
        assert n_cyl == 1, f"Cylindrical faces: expected 1, got {n_cyl}"
        assert n_plane == 2, f"Planar faces: expected 2, got {n_plane}"
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
    
        # Center of mass at origin (symmetry)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected (0,0,0), got ({com.x}, {com.y}, {com.z})"
        )
    
        # Volume check
        expected_vol = math.pi * (r ** 2) * h
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00003219/gpt_generated.stl')
