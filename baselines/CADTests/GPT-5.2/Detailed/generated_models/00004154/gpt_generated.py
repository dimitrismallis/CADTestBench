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
        L = 0.70588
        W = 0.40809
        H = 0.22059
        R = 0.08
    
        # --- Step 1: Create box (centered on origin by default) ---
        result = cq.Workplane("XY").box(L, W, H)
    
        # --- Step 2: Fillet the vertical edges only (edges parallel to Z) ---
        result = result.edges("|Z").fillet(R)
    
        # --- Step 3: Translate so base is centered at the origin (x=y=0) and sits on Z=0 ---
        result = result.translate((0, 0, H / 2.0))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should match specified L, W, H (fillets do not change extents)
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # Base should be on Z=0 and centered in X/Y at origin
        assert abs(bb.zmin - 0.0) < TOL, f"Base Z min: expected 0.0, got {bb.zmin}"
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"Center X: expected 0.0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0 - 0.0) < TOL, f"Center Y: expected 0.0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Fillet radius feasibility check (must be <= min(L,W)/2)
        assert R <= min(L, W) / 2.0 + 1e-9, f"Fillet radius too large: R={R}, min(L,W)/2={min(L,W)/2.0}"
    
        # Cylindrical faces should exist due to vertical edge fillets; typically 4 (one per vertical edge)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 from 4 vertical edge fillets, got {cyl_faces}"
    
        # Sharp corner-edge points (at the original vertical edges) should now be outside the solid.
        # Pick points exactly at the former sharp vertical edges but slightly inset from top/bottom to avoid end-cap details.
        z_mid = H * 0.5
        # Former sharp edges were at (±L/2, ±W/2, z). After fillet, those points should be outside.
        corner_points = [
            ( L/2.0,  W/2.0, z_mid),
            ( L/2.0, -W/2.0, z_mid),
            (-L/2.0,  W/2.0, z_mid),
            (-L/2.0, -W/2.0, z_mid),
        ]
        for p in corner_points:
            inside = solid.isInside(p, tolerance=1e-9)
            assert inside is False, f"Former sharp corner point should be outside after fillet: point={p}, isInside={inside}"
    
        # Volume sanity: should be less than sharp box volume but not drastically
        sharp_vol = L * W * H
        actual_vol = solid.Volume()
        assert actual_vol < sharp_vol, f"Volume: expected < sharp box volume {sharp_vol}, got {actual_vol}"
        assert actual_vol > 0.7 * sharp_vol, f"Volume: expected > {0.7*sharp_vol} (sanity), got {actual_vol}"
    
        # Center of mass should be at (0,0,H/2) due to symmetry and translation
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"COM X: expected 0.0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"COM Y: expected 0.0, got {com.y}"
        assert abs(com.z - H / 2.0) < TOL, f"COM Z: expected {H/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00004154/gpt_generated.stl')
