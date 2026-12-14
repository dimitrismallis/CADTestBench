import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.23418
        W = 0.617188
        H = 0.75
    
        cyl_d = 0.380469
        cyl_r = cyl_d / 2.0
    
        pad = 0.118359  # padding from LENGTH edges
    
        # Cylinders along X, length constrained by padding from X ends
        cyl_len_x = L - 2.0 * pad
    
        # Place cylinders under the brick, but ensure a tiny overlap for robust fusion
        eps = 1e-3
        z_cyl_center = (-H / 2.0) - cyl_r + eps  # overlap into brick by eps
    
        # Keep cylinders within footprint in Y
        y_off = (W / 2.0) - cyl_r
        assert y_off >= -1e-9, "Cylinder diameter exceeds brick width; cannot place within footprint."
    
        # --- Step 1: Base rectangular prism ---
        brick = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Two bottom cylinders (parallel, symmetric) ---
        cyl1 = (
            cq.Workplane("YZ")
            .center(+y_off, z_cyl_center)  # (Y, Z) on YZ plane
            .circle(cyl_r)
            .extrude(cyl_len_x)
            .translate((-cyl_len_x / 2.0, 0, 0))
        )
        cyl2 = (
            cq.Workplane("YZ")
            .center(-y_off, z_cyl_center)
            .circle(cyl_r)
            .extrude(cyl_len_x)
            .translate((-cyl_len_x / 2.0, 0, 0))
        )
    
        # Fuse into one solid; use combine via union on the solid context
        result = brick.union(cyl1).union(cyl2)
    
        # --- Final object verification ---
        TOL = 2e-3  # allow for eps overlap affecting zmin by ~eps
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = L
        expected_y = W
        expected_z = H + cyl_d  # overall height remains essentially H + d (zmin shifts up by eps)
    
        assert abs(bb.xlen - expected_x) < 1e-4, f"BB X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 1e-4, f"BB Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"BB Z length: expected {expected_z}, got {bb.zlen}"
    
        assert abs(bb.zmax - (H / 2.0)) < 1e-4, f"BB zmax: expected {H/2.0}, got {bb.zmax}"
        expected_zmin = (-(H / 2.0) - cyl_d) + eps
        assert abs(bb.zmin - expected_zmin) < TOL, f"BB zmin: expected {expected_zmin}, got {bb.zmin}"
    
        # Must be a single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: subtract approximate overlap between cylinders and brick (a thin slice of thickness eps).
        # Overlap volume per cylinder approx = (pi*r^2)*eps (since overlap is a slab into brick).
        box_vol = L * W * H
        cyl_vol = math.pi * (cyl_r ** 2) * cyl_len_x
        overlap_approx = 2.0 * (math.pi * (cyl_r ** 2) * eps)
        expected_vol = box_vol + 2.0 * cyl_vol - overlap_approx
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 5e-3, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Cylindrical faces: 2 curved faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Symmetry about origin in X and Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"COM XY: expected (0,0), got ({com.x},{com.y})"
    
        # Containment near cylinder ends along X
        x_end = (cyl_len_x / 2.0) - 1e-3
        for sgn in (+1, -1):
            pt1 = (sgn * x_end, +y_off, z_cyl_center)
            pt2 = (sgn * x_end, -y_off, z_cyl_center)
            assert solid.isInside(pt1, tolerance=1e-6), f"Containment: expected point {pt1} inside solid"
            assert solid.isInside(pt2, tolerance=1e-6), f"Containment: expected point {pt2} inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520321/gpt_generated.stl')
