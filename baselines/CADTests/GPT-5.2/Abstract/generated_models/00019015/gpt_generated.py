import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cyl_d = 60.0          # large diameter
        cyl_r = cyl_d / 2.0
        cyl_h = 12.0          # short height
    
        bar_len = 66.0        # slightly longer than cylinder diameter
        bar_w = 14.0          # narrow
        bar_h = 8.0           # short
    
        # --- Step 1: Short, large-diameter cylinder (vertical, centered at origin) ---
        cylinder = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Step 2: Short, narrow rectangular prism placed on top of cylinder ---
        # Cylinder spans z in [-cyl_h/2, +cyl_h/2], so cylinder top is at +cyl_h/2.
        # Place bar so its bottom is at z = cyl_h/2 -> center z = cyl_h/2 + bar_h/2
        bar_center_z = cyl_h / 2.0 + bar_h / 2.0
        bar = (
            cq.Workplane("XY")
            .box(bar_len, bar_w, bar_h, centered=True)
            .translate((0, 0, bar_center_z))
        )
    
        # --- Step 3: Union into final model ---
        result = cylinder.union(bar)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        # X should be governed by bar length (bar longer than cyl diameter)
        assert abs(bb.xlen - bar_len) < TOL, f"Overall X length: expected {bar_len}, got {bb.xlen}"
        # Y should be governed by cylinder diameter (cylinder wider than bar)
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y length: expected {cyl_d}, got {bb.ylen}"
        # Z should be cylinder height + bar height (bar sits on top)
        expected_z = cyl_h + bar_h
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z length: expected {expected_z}, got {bb.zlen}"
    
        # Bounding box min/max Z locations (useful to ensure stacking is correct)
        assert abs(bb.zmin - (-cyl_h / 2.0)) < TOL, f"bb.zmin: expected {-cyl_h/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (cyl_h / 2.0 + bar_h)) < TOL, f"bb.zmax: expected {cyl_h/2.0 + bar_h}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check (union with coincident interface plane -> no overlap volume)
        cyl_vol = math.pi * (cyl_r ** 2) * cyl_h
        bar_vol = bar_len * bar_w * bar_h
        expected_vol = cyl_vol + bar_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Feature presence checks:
        # Cylinder should contribute exactly one cylindrical face (its outer wall).
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 1, f"Cylindrical faces: expected 1 (cylinder wall), got {cyl_face_count}"
    
        # Prism contributes planar faces; overall should have multiple planar faces.
        plane_face_count = result.faces("%Plane").size()
        assert plane_face_count >= 8, f"Planar faces: expected at least 8, got {plane_face_count}"
    
        # Center-of-mass should be above 0 (because bar adds mass on top)
        com = cq.Shape.centerOfMass(solid)
        assert com.z > 0, f"Center of mass z: expected > 0 due to bar on top, got {com.z}"
    
        # Containment sanity checks:
        # Point near cylinder center below the interface should be inside.
        assert solid.isInside((0, 0, 0), tolerance=1e-6), "Point (0,0,0) expected inside (cylinder core), but is outside"
        # Point near top center of bar should be inside.
        assert solid.isInside((0, 0, cyl_h / 2.0 + bar_h - 0.1), tolerance=1e-6), (
            "Point near top of bar expected inside, but is outside"
        )
        # Point outside in +Y beyond cylinder radius should be outside.
        assert not solid.isInside((0, cyl_r + 1.0, 0), tolerance=1e-6), (
            "Point outside cylinder radius expected outside, but is inside"
        )
        # Point outside in +X beyond bar length/2 should be outside (bar sets X-extent)
        assert not solid.isInside((bar_len / 2.0 + 1.0, 0, bar_center_z), tolerance=1e-6), (
            "Point beyond bar end expected outside, but is inside"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00019015/gpt_generated.stl')
