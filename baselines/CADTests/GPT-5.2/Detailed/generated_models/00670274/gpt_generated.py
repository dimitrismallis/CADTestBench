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
        # --- Parameters (units as given) ---
        L = 0.333015
        W = 0.908225
        H = 0.006055
    
        cut = 0.090822  # square cutout size (x and y)
        cut_depth = H   # as deep as the rectangle height (through)
    
        # --- Step 1: Base rectangular plate (centered on origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Four corner square cutouts (through full thickness) ---
        x0 = L / 2 - cut / 2
        y0 = W / 2 - cut / 2
        pocket_centers = [(sx * x0, sy * y0) for sx in (-1, 1) for sy in (-1, 1)]
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pocket_centers)
            .rect(cut, cut)
            .cutBlind(-cut_depth)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall length (X): expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y): expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z): expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base minus 4 through pockets
        base_vol = L * W * H
        pocket_vol = 4 * (cut * cut * H)
        expected_vol = base_vol - pocket_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-9, abs(expected_vol) * 5e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face counts:
        # Each corner cutout splits the two adjacent outer side faces into two coplanar faces each.
        # - Horizontal planar faces: 2 (top and bottom)
        # - Vertical planar faces: 12 (8 outer coplanar fragments + 4 pocket interior walls)
        # => total planar faces: 14
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 14, f"Planar face count: expected 14, got {plane_faces}"
    
        vertical_plane_faces = result.faces("%Plane").faces("#Z").size()
        assert vertical_plane_faces == 12, f"Vertical planar faces (#Z): expected 12, got {vertical_plane_faces}"
    
        horizontal_plane_faces = result.faces("%Plane").faces("|Z").size()
        assert horizontal_plane_faces == 2, f"Horizontal planar faces (|Z): expected 2, got {horizontal_plane_faces}"
    
        # Verify pockets exist by sampling points that should be void (inside cutout regions)
        z_probe = bb.zmax - H * 0.1  # near the top surface, but within thickness
        for (cx, cy) in pocket_centers:
            assert not solid.isInside((cx, cy, z_probe), tolerance=1e-7), (
                f"Pocket void check failed at ({cx}, {cy}): expected outside solid, but isInside=True"
            )
    
        # Verify solid remains in the middle
        assert solid.isInside((0, 0, 0), tolerance=1e-7), (
            "Center point: expected inside solid, got isInside=False"
        )
    
        # Verify that points just inside the original outer corners are also void (confirms corner placement)
        # Take a point very near each outer corner, but still within the removed square region.
        eps = cut * 0.1
        corner_points = [
            ( sx * (L/2 - eps), sy * (W/2 - eps) )
            for sx in (-1, 1) for sy in (-1, 1)
        ]
        for (x, y) in corner_points:
            assert not solid.isInside((x, y, z_probe), tolerance=1e-7), (
                f"Corner-region void check failed at ({x}, {y}): expected outside solid, but isInside=True"
            )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670274/gpt_generated.stl')
