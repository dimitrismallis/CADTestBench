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
        # --- Parameters (given) ---
        cyl_h = 0.325804
        cyl_d = 0.651607
        cyl_r = cyl_d / 2.0
    
        blk_w = 0.201998   # narrow width (Y)
        blk_h = 0.065161   # very short height (Z)
        blk_l = 0.839006   # length (X)
    
        # --- Placement tweaks ---
        # Make it protrude from +Y side (one "sector" of cylinder), yet still intersect for a proper fuse.
        protrude = blk_w / 4.0
        y_shift = cyl_r - blk_w / 2.0 + protrude
    
        # Ensure Z-overlap: embed block slightly into the cylinder top so union fuses.
        embed = 0.010  # how much the block penetrates below cylinder top
        # Cylinder is centered at Z=0, so cylinder top is at +cyl_h/2.
        z_center = (cyl_h / 2.0) - embed + (blk_h / 2.0)
    
        # --- Step 1: Base cylinder (short, wide) ---
        base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Step 2: Rectangular block attached near the top, centered in X, offset in +Y ---
        block = (
            cq.Workplane("XY")
            .box(blk_l, blk_w, blk_h, centered=True)
            .translate((0.0, y_shift, z_center))
        )
    
        result = base.union(block)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Analytical block extents
        block_ymin = y_shift - blk_w / 2.0
        block_ymax = y_shift + blk_w / 2.0
        block_zmax = z_center + blk_h / 2.0
    
        # Expected extents
        exp_x = blk_l
        exp_ymin = min(-cyl_r, block_ymin)
        exp_ymax = max(cyl_r, block_ymax)
        exp_y = exp_ymax - exp_ymin
    
        exp_zmin = -cyl_h / 2.0
        exp_zmax = block_zmax  # top should be block top (above cylinder top)
        exp_z = exp_zmax - exp_zmin
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Must be a single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Centering / intentional offset
        c = solid.Center()
        assert abs(c.x - 0.0) < TOL, f"Center X: expected 0, got {c.x}"
        assert c.y > 0.0, f"Center Y: expected > 0 due to protruding block, got {c.y}"
    
        # Cylinder top and block placement logic checks
        cyl_top = cyl_h / 2.0
        block_zmin = z_center - blk_h / 2.0
        assert block_zmin < cyl_top - 1e-9, (
            f"Z-intersection: expected block bottom < cylinder top for fuse; got block_zmin={block_zmin}, cyl_top={cyl_top}"
        )
        assert block_zmax > cyl_top + 1e-9, (
            f"Slightly raised: expected block top > cylinder top; got block_zmax={block_zmax}, cyl_top={cyl_top}"
        )
    
        # Protrusion beyond cylinder on +Y side
        assert block_ymax > cyl_r + 1e-9, f"Protrusion: expected block_ymax > cyl_r; got {block_ymax} vs {cyl_r}"
    
        # Cylindrical face existence
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected at least 1, got {cyl_faces}"
    
        # Volume bounds
        cyl_vol = math.pi * (cyl_r ** 2) * cyl_h
        box_vol = blk_l * blk_w * blk_h
        v = solid.Volume()
        assert v > cyl_vol, f"Volume: expected > cylinder volume {cyl_vol}, got {v}"
        assert v < cyl_vol + box_vol, f"Volume: expected < cyl+box {cyl_vol + box_vol}, got {v}"
    
        # Planar face sanity
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 6, f"Planar faces: expected >= 6, got {planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00689273/gpt_generated.stl')
