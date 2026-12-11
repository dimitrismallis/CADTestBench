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
        # --- Parameters (units as given in prompt) ---
        L = 0.75
        W = 0.1875
        H = 0.00391
        hole_d = 0.12512
        hole_r = hole_d / 2.0
    
        # --- Step 1: Create rectangular block (centered on origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut a centered circular through-hole (from top face) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # 1) Overall bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # 2) Ensure single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # 3) Hole indication: exactly one cylindrical face (the through-hole wall)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (hole wall), got {cyl_faces}"
    
        # 4) Containment checks: center should be void (hole), corner should be material
        # Choose points slightly inset from faces to avoid boundary classification issues.
        z_in = H / 2.0 - 100 * TOL
        pt_center = (0.0, 0.0, z_in)
        pt_corner = (L / 2.0 - 100 * TOL, W / 2.0 - 100 * TOL, z_in)
    
        inside_center = solid.isInside(pt_center)
        inside_corner = solid.isInside(pt_corner)
    
        assert inside_center is False, (
            f"Containment at hole center: expected False (void), got {inside_center} at point {pt_center}"
        )
        assert inside_corner is True, (
            f"Containment near corner: expected True (material), got {inside_corner} at point {pt_corner}"
        )
    
        # 5) Volume check: block minus cylindrical void
        expected_block_vol = L * W * H
        expected_hole_vol = math.pi * (hole_r ** 2) * H
        expected_vol = expected_block_vol - expected_hole_vol
        actual_vol = solid.Volume()
    
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, (
            f"Volume: expected {expected_vol} (block {expected_block_vol} - hole {expected_hole_vol}), "
            f"got {actual_vol}, rel_err={rel_err}"
        )
    
        # 6) Symmetry: center of mass at origin (hole is centered)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected ~0, got {com.z}"
    
        # 7) Planar faces count should be 6 (top/bottom + 4 sides); hole adds cylindrical face only
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 6, f"Planar faces: expected 6, got {planar_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00000633/gpt_generated.stl')
