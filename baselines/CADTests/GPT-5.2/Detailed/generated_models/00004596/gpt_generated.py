import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        height = 1.5
        outer_d = 0.75
        inner_d = 0.3125
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Create outer cylinder (axis along +Z initially) ---
        result = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Step 2: Cut inner through-hole (coaxial cylinder cut) ---
        inner_cut = cq.Workplane("XY").cylinder(height + 0.2, inner_r)  # slightly longer to guarantee full cut
        result = result.cut(inner_cut)
    
        # --- Step 3: Orient horizontally (rotate so axis aligns with +X) ---
        # Rotate about Y axis: Z-axis -> X-axis
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: after rotation, length should be along X
        assert abs(bb.xlen - height) < TOL, f"X length (tube length): expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Y length (outer diameter): expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - outer_d) < TOL, f"Z length (outer diameter): expected {outer_d}, got {bb.zlen}"
    
        # Center of mass should remain at origin for symmetric tube
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # Volume check: V = pi*(Ro^2 - Ri^2)*H
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
        )
    
        # Topology sanity: exactly 1 solid, two cylindrical faces (outer + inner)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Exactly two planar annular end faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (ends), got {planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00004596/gpt_generated.stl')
