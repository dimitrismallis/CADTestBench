import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        Lx = 40.0
        Ly = 30.0
        tx = 10.0  # remaining strip thickness along +Y edge
        ty = 10.0  # remaining strip thickness along +X edge
        H = 6.0
    
        # Removed corner rectangle dimensions
        inner_w = Lx - ty
        inner_h = Ly - tx
    
        # Place cutout in the +X,+Y corner of the outer rectangle
        inner_center_x = (Lx - inner_w) / 2.0  # = ty/2
        inner_center_y = (Ly - inner_h) / 2.0  # = tx/2
    
        # --- Step 1: Outer block ---
        result = cq.Workplane("XY").rect(Lx, Ly).extrude(H)
    
        # --- Step 2: Corner cut to form L shape ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(inner_center_x, inner_center_y)
            .rect(inner_w, inner_h)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - Lx) < TOL, f"X size: expected {Lx}, got {bb.xlen}"
        assert abs(bb.ylen - Ly) < TOL, f"Y size: expected {Ly}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z size: expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check
        outer_area = Lx * Ly
        removed_area = inner_w * inner_h
        expected_vol = (outer_area - removed_area) * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face checks
        n_faces_total = result.faces().size()
        n_faces_planar = result.faces("%Plane").size()
        assert n_faces_total == n_faces_planar, (
            f"Planar faces: expected all planar ({n_faces_total}), got planar {n_faces_planar}"
        )
        expected_faces = 8
        assert n_faces_total == expected_faces, f"Face count: expected {expected_faces}, got {n_faces_total}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Containment checks at mid-height
        z_mid = H / 2.0
        # Point in removed corner (+X,+Y) should be outside
        assert not solid.isInside((Lx/2.0 - 0.5*ty, Ly/2.0 - 0.5*tx, z_mid), tolerance=1e-6), (
            "Cutout containment: expected point in cutout to be outside, but it was inside"
        )
        # Points in remaining legs should be inside
        assert solid.isInside((Lx/2.0 - 0.5*ty, -Ly/2.0 + 1.0, z_mid), tolerance=1e-6), (
            "Material containment: expected point in +X strip to be inside, but it was outside"
        )
        assert solid.isInside((-Lx/2.0 + 1.0, Ly/2.0 - 0.5*tx, z_mid), tolerance=1e-6), (
            "Material containment: expected point in +Y strip to be inside, but it was outside"
        )
    
        # Center of mass: since material is removed from the +X,+Y corner,
        # COM shifts toward the opposite quadrant (-X,-Y).
        com = cq.Shape.centerOfMass(solid)
        assert com.x < 0 and com.y < 0, f"COM quadrant: expected (-,-), got ({com.x:.3f}, {com.y:.3f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00996329/gpt_generated.stl')
