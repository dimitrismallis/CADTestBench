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
        cyl_h = 1.5
        cyl_d = 0.6
        cyl_r = cyl_d / 2.0
    
        cut_l = 0.235
        cut_w = cyl_d
        cut_h = 0.292
    
        # --- Step 1: Base cylinder (axis along +Z), centered at origin ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Step 2: Rectangular cut from the top center, extending downward ---
        # Box spans: X in [0, cut_l], Y in [-cut_w/2, +cut_w/2], Z in [top-cut_h, top]
        cut_tool = (
            cq.Workplane("XY")
            .box(cut_l, cut_w, cut_h, centered=(False, True, False))
            .translate((0.0, 0.0, cyl_h / 2.0 - cut_h))
        )
    
        result = result.cut(cut_tool)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box should remain that of the original cylinder
        assert abs(bb.xlen - cyl_d) < TOL, f"BB X length: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"BB Y length: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < TOL, f"BB Z length: expected {cyl_h}, got {bb.zlen}"
        assert abs(bb.zmax - (cyl_h / 2.0)) < TOL, f"BB zmax: expected {cyl_h/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-cyl_h / 2.0)) < TOL, f"BB zmin: expected {-cyl_h/2.0}, got {bb.zmin}"
    
        # Single solid expected
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume: cylinder minus intersection volume between cylinder and the rectangular cut tool.
        cyl_vol = math.pi * cyl_r**2 * cyl_h
    
        # 2D removed area is the portion of the disk with x in [0, cut_l]:
        # A = ∫_{0}^{cut_l} 2*sqrt(r^2 - x^2) dx
        # Using integral: ∫ 2*sqrt(r^2-x^2) dx = x*sqrt(r^2-x^2) + r^2*asin(x/r)
        x = cut_l
        assert x <= cyl_r + 1e-9, f"Cut length must be <= radius for analytic volume check; got {x} > {cyl_r}"
        area_removed = x * math.sqrt(max(cyl_r**2 - x**2, 0.0)) + cyl_r**2 * math.asin(x / cyl_r)
        removed_vol = area_removed * cut_h
    
        expected_vol = cyl_vol - removed_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}, "
            f"delta={(actual_vol-expected_vol):.6f}"
        )
    
        # Face type expectations:
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer wall), got {cyl_faces}"
        assert plane_faces >= 5, f"Planar faces: expected at least 5 (top/bottom + cut planes), got {plane_faces}"
    
        # Containment checks
        z_top = cyl_h / 2.0
        pt_in_cut = (cut_l * 0.5, 0.0, z_top - cut_h * 0.5)
        pt_sym = (-cut_l * 0.5, 0.0, z_top - cut_h * 0.5)
        assert not solid.isInside(pt_in_cut, tolerance=1e-6), f"Cut region point should be outside, but is inside: {pt_in_cut}"
        assert solid.isInside(pt_sym, tolerance=1e-6), f"Symmetric point should be inside, but is outside: {pt_sym}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00001615/gpt_generated.stl')
