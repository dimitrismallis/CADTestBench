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
        bulb_r = 5.0                 # small circle radius
        bulb_h = 4.0                 # "slightly" extruded
    
        stem_w = 6.0                 # rectangle width (X direction)
        stem_l = 120.0               # very long rectangle length (Y direction)
        stem_h = 3.2                 # slightly less than bulb height
        assert stem_h < bulb_h
    
        # Small overlaps to guarantee a fused union (avoid edge/face-touch-only unions)
        fuse_eps_y = 0.2             # overlap into bulb along Y
        fuse_eps_z = 0.2             # overlap into bulb along Z
    
        # --- Step 1: Bulb (small circle extruded slightly) ---
        bulb = cq.Workplane("XY").circle(bulb_r).extrude(bulb_h)
    
        # --- Step 2: Stem (very long rectangle attached at the bulb's top edge) ---
        # Intention: stem begins at bulb's top edge in +Y, but we overlap slightly for a robust union.
        # Place stem so its near edge is at y = bulb_r - fuse_eps_y.
        # Place stem so its bottom starts at z = bulb_h - fuse_eps_z.
        stem = (
            cq.Workplane("XY")
            .workplane(offset=bulb_h - fuse_eps_z)
            .center(0, (bulb_r - fuse_eps_y) + stem_l / 2.0)
            .rect(stem_w, stem_l)
            .extrude(stem_h)
        )
    
        result = bulb.union(stem)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        exp_x = max(2 * bulb_r, stem_w)
    
        # Bulb spans y in [-r, +r]
        # Stem spans y in [bulb_r - eps_y, bulb_r - eps_y + stem_l]
        exp_ymin = -bulb_r
        exp_ymax = max(bulb_r, (bulb_r - fuse_eps_y + stem_l))
        exp_ylen = exp_ymax - exp_ymin
    
        # Z: bulb is [0, bulb_h]; stem is [bulb_h-eps_z, bulb_h-eps_z+stem_h]
        exp_zmin = 0.0
        exp_zmax = max(bulb_h, (bulb_h - fuse_eps_z + stem_h))
        exp_zlen = exp_zmax - exp_zmin
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ymin - exp_ymin) < TOL, f"Overall Y min: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"Overall Y max: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zmin - exp_zmin) < TOL, f"Overall Z min: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"Overall Z max: expected {exp_zmax}, got {bb.zmax}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        # Solid count: should now be one fused solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Face-type sanity: cylindrical faces from the bulb side should exist
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 (bulb side), got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 6, f"Planar faces: expected >=6, got {plane_faces}"
    
        # Volume check: bulb + stem - overlap
        # Overlap region is a rectangular prism where the stem intrudes into the bulb volume:
        # y overlap depth ~= fuse_eps_y (stem extends eps_y into bulb beyond y=bulb_r)
        # z overlap height ~= fuse_eps_z (stem starts fuse_eps_z below bulb top)
        # x overlap width = stem_w
        overlap_vol = stem_w * fuse_eps_y * fuse_eps_z
        exp_vol = (math.pi * bulb_r**2 * bulb_h) + (stem_w * stem_l * stem_h) - overlap_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.03, (
            f"Volume: expected ~{exp_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Containment: point in stem should be inside
        stem_pt = (0.0, (bulb_r - fuse_eps_y) + stem_l * 0.5, (bulb_h - fuse_eps_z) + stem_h * 0.5)
        assert solid.isInside(stem_pt, tolerance=1e-6), (
            f"Containment: expected point {stem_pt} to be inside stem, but it is outside"
        )
    
        # Containment: point above bulb center but below bulb top should still be inside bulb
        bulb_pt = (0.0, 0.0, bulb_h * 0.5)
        assert solid.isInside(bulb_pt, tolerance=1e-6), (
            f"Containment: expected point {bulb_pt} to be inside bulb, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520699/gpt_generated.stl')
