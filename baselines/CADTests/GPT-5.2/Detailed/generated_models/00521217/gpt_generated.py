import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given in prompt) ---
        d1 = 0.059646
        h1 = 0.750036
    
        d2 = d1 / 2.0                  # 0.029823
        h2 = 5.0 * h1                  # 3.75018
    
        r1 = d1 / 2.0
        r2 = d2 / 2.0
    
        # --- Step 1: Main (large) cylinder, centered about Z=0, height along +Z/-Z ---
        # CadQuery cylinder() is centered on the workplane by default (like box), so it spans [-h/2, +h/2].
        main = cq.Workplane("XY").cylinder(h1, r1)
    
        # --- Step 2: Secondary (smaller, longer) cylinder attached to bottom of main ---
        # Place it so its top is at z = -h1/2 and it extends downward by h2.
        # Its center z will be: zc = (-h1/2) - (h2/2)
        zc2 = (-h1 / 2.0) - (h2 / 2.0)
        small = cq.Workplane("XY").center(0, 0).workplane(offset=zc2).cylinder(h2, r2)
    
        # --- Step 3: Union into final solid ---
        result = main.union(small)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        # X, Y: set by largest diameter d1
        exp_xlen = d1
        exp_ylen = d1
        # Z: top at +h1/2, bottom at (-h1/2 - h2)
        exp_zlen = h1 + h2
    
        assert abs(bb.xlen - exp_xlen) < 1e-5, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < 1e-5, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < 1e-5, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        exp_zmax = h1 / 2.0
        exp_zmin = -h1 / 2.0 - h2
        assert abs(bb.zmax - exp_zmax) < 1e-5, f"Z max: expected {exp_zmax}, got {bb.zmax}"
        assert abs(bb.zmin - exp_zmin) < 1e-5, f"Z min: expected {exp_zmin}, got {bb.zmin}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Face type counts: 2 cylindrical faces (one for each diameter section).
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two coaxial sections), got {cyl_faces}"
    
        # Planar faces:
        # - top of main cylinder (1)
        # - bottom of small cylinder (1)
        # - annular "shoulder" at the step (1) (created by union)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 3, f"Planar faces: expected 3 (top, bottom, shoulder), got {plane_faces}"
    
        # Volume check (union of touching solids, no overlap): V = V1 + V2
        exp_vol = math.pi * (r1 ** 2) * h1 + math.pi * (r2 ** 2) * h2
        got_vol = solid.Volume()
        # Use tight tolerance; kernel should compute this exactly for cylinders
        assert abs(got_vol - exp_vol) / exp_vol < 1e-6, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Coaxial alignment check: shape should be centered on X=0 and Y=0 by symmetry
        c = solid.Center()
        assert abs(c.x) < 1e-8 and abs(c.y) < 1e-8, f"Center X/Y: expected ~0, got ({c.x}, {c.y})"
    
        # Ensure there is material at axis near top and near bottom (sanity for placement)
        assert solid.isInside((0, 0, exp_zmax - 1e-4), tolerance=1e-9), "Inside check near top axis: expected inside, got outside"
        assert solid.isInside((0, 0, exp_zmin + 1e-4), tolerance=1e-9), "Inside check near bottom axis: expected inside, got outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00521217/gpt_generated.stl')
