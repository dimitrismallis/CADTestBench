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
        # --- Parameters (mm) ---
        cyl_d = 30.0           # wide cylinder diameter
        cyl_h = 12.0           # short cylinder height
    
        block_len = 40.0       # longer than cylinder diameter (requirement)
        block_w = 8.0          # narrow (tangential direction, Y)
        block_h = 4.0          # very short (vertical, Z)
    
        # Small overlap to ensure boolean fusion (mm)
        overlap = 0.5
    
        R = cyl_d / 2.0
        top_z = cyl_h / 2.0
    
        # Place block so its inner face slightly penetrates cylinder:
        # x_min = R - overlap => x0 = (R - overlap) + L/2
        block_center_x = (R - overlap) + block_len / 2.0
    
        # Put block on the top: its bottom at z=+cyl_h/2, so center z = top - block_h/2
        block_center_z = top_z - block_h / 2.0
    
        # --- Step 1: Short, wide cylinder body ---
        body = cq.Workplane("XY").cylinder(cyl_h, R)
    
        # --- Step 2: Rectangular block extruding outward from one sector, top-center ---
        mouthpiece = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(block_center_x, 0.0, block_center_z))
            .box(block_len, block_w, block_h, centered=True)
        )
    
        result = body.union(mouthpiece)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box:
        # X extends from -R (cylinder) to (R - overlap + block_len) (block outer end)
        expected_xmin = -R
        expected_xmax = (R - overlap) + block_len
        expected_xlen = expected_xmax - expected_xmin
    
        expected_ylen = max(cyl_d, block_w)  # cylinder dominates
        # Z should remain cylinder height because block sits within top extent (not above top face)
        expected_zlen = cyl_h
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Ensure block is indeed longer than cylinder diameter (design intent)
        assert block_len > cyl_d, f"Block length must exceed cylinder diameter: cyl_d={cyl_d}, block_len={block_len}"
    
        # Check extents precisely
        assert abs(bb.xmin - expected_xmin) < TOL, f"Xmin: expected {expected_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - expected_xmax) < TOL, f"Xmax: expected {expected_xmax}, got {bb.xmax}"
        assert abs(bb.zmax - (cyl_h / 2.0)) < TOL, f"Zmax: expected {cyl_h/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-cyl_h / 2.0)) < TOL, f"Zmin: expected {-cyl_h/2.0}, got {bb.zmin}"
    
        # Face type sanity: at least one cylindrical face should exist
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1, got {cyl_faces}"
    
        # Solids: should be a single fused solid now that we have overlap
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check:
        cyl_vol = math.pi * (R ** 2) * cyl_h
        block_vol = block_len * block_w * block_h
        v = solid.Volume()
        assert v > cyl_vol, f"Volume: expected > cylinder-only {cyl_vol:.3f}, got {v:.3f}"
        assert v < (cyl_vol + block_vol), (
            f"Volume: expected < cylinder+block (no overlap) {cyl_vol + block_vol:.3f}, got {v:.3f}"
        )
    
        # Containment checks:
        assert solid.isInside((0, 0, 0), tolerance=1e-6), "Containment: expected (0,0,0) inside the cylinder body"
        # point well inside the mouthpiece
        assert solid.isInside((R + block_len * 0.6, 0, top_z - block_h * 0.5), tolerance=1e-6), (
            "Containment: expected point inside mouthpiece"
        )
        # Above top face should be outside (block does not rise above top)
        assert not solid.isInside((0, 0, top_z + 0.5), tolerance=1e-6), (
            "Containment: expected point above top face to be outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00689273/gpt_generated.stl')
