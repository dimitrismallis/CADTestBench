import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        dia = 0.375
        r = dia / 2.0
        h = 0.691189
        top_len = 0.208765
    
        # Slanted plane definition in YZ
        y0 = +r                  # base on +Y side
        y1 = +r - top_len         # top shifted toward -Y
        y2 = -r                  # base on -Y side
    
        # --- Step 1: Base cylinder (axis +Z), base at Z=0 ---
        cyl = cq.Workplane("XY").cylinder(h, r, centered=(True, True, False))
    
        # --- Step 2: Build cutter as triangle prism, then restrict cutter to only +Y half-space ---
        extrude_len = 3.0 * r  # spans X
        tri_prism = (
            cq.Workplane("YZ")
            .moveTo(y0, 0.0)
            .lineTo(y1, h)
            .lineTo(y2, 0.0)
            .close()
            .extrude(extrude_len)
            .translate((-extrude_len / 2.0, 0, 0))  # center in X
        )
    
        # Restrict to +Y region so we only remove material on +Y side of the cylinder
        # Big box: X spans, Y from 0 to +big, Z spans
        big = 10.0 * dia
        y_box = (
            cq.Workplane("XY")
            .box(extrude_len * 2.0, big, h * 2.0, centered=(True, False, True))
            .translate((0, 0.0, h / 2.0))  # put box Z center at h/2 and Y min at 0
        )
    
        cutter = tri_prism.intersect(y_box)
    
        result = cyl.cut(cutter)
    
        # --- Step 3: Positioning: center bbox in XY, keep base at Z=0 ---
        s0 = result.val()
        bb0 = s0.BoundingBox()
        cx = 0.5 * (bb0.xmin + bb0.xmax)
        cy = 0.5 * (bb0.ymin + bb0.ymax)
        result = result.translate((-cx, -cy, 0))
    
        # --- Final object verification ---
        TOL = 1e-3
        s = result.val()
        bb = s.BoundingBox()
    
        # Height preserved, base at 0
        assert abs(bb.zlen - h) < 5e-3, f"Overall Z length: expected ~{h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 5e-3, f"Base Z: expected ~0, got {bb.zmin}"
    
        # Cylinder diameter bounds should not grow; X should remain ~dia, Y should be <= dia
        assert abs(bb.xlen - dia) < 5e-3, f"Overall X length: expected ~{dia}, got {bb.xlen}"
        assert bb.ylen <= dia + 5e-3, f"Overall Y length: expected <=~{dia}, got {bb.ylen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume should be around 2/3 of full, tolerate broad range but avoid severe overcut
        full_vol = math.pi * (r ** 2) * h
        frac = s.Volume() / full_vol
        assert frac < 0.90, f"Volume reduction: expected < 90% of full, got {frac:.3f} of full"
        assert frac > 0.50, f"Volume reduction: expected > 50% of full, got {frac:.3f} of full"
    
        # Surfaces: should have cylindrical outer face + planar faces including cut
        assert result.faces("%CYLINDER").size() >= 1, (
            f"Cylindrical faces: expected >=1, got {result.faces('%CYLINDER').size()}"
        )
        assert result.faces("%PLANE").size() >= 3, (
            f"Planar faces: expected >=3 (top,bottom,cut), got {result.faces('%PLANE').size()}"
        )
    
        # Centered in XY after translate
        assert abs(0.5 * (bb.xmin + bb.xmax)) < 5e-3, (
            f"Centered X: expected ~0, got {0.5*(bb.xmin+bb.xmax)}"
        )
        assert abs(0.5 * (bb.ymin + bb.ymax)) < 5e-3, (
            f"Centered Y: expected ~0, got {0.5*(bb.ymin+bb.ymax)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00036518/gpt_generated.stl')
