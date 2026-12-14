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
        L = 0.75
        W = 0.5
        H = 0.75
    
        cut_L = 0.25
        cut_W = 0.5
        cut_D = 0.25
    
        # --- Step 1: Base block ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Top-aligned cutout ---
        y_center = (W / 2.0) - (cut_W / 2.0)
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0.0, y_center)
            .rect(cut_L, cut_W)
            .cutBlind(-cut_D)
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        c = solid.Center()
        assert abs(c.x) < TOL, f"Solid COM X: expected ~0, got {c.x}"
        assert abs(c.y) < TOL, f"Solid COM Y: expected ~0, got {c.y}"
    
        V_base = L * W * H
        V_cut = cut_L * cut_W * cut_D
        z_cut = (H / 2.0) - (cut_D / 2.0)
        expected_cz = (V_base * 0.0 - V_cut * z_cut) / (V_base - V_cut)
        assert abs(c.z - expected_cz) < 1e-9, f"Solid COM Z: expected {expected_cz}, got {c.z}"
    
        expected_vol = V_base - V_cut
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-7, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar face count: expected 10, got {planar_faces}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Pocket bottom face exists at z = H/2 - cut_D
        pocket_z = H / 2.0 - cut_D
        faces_at_pocket_z = [f for f in result.faces("%Plane").vals() if abs(f.CenterOfBoundBox().z - pocket_z) < 1e-8]
        assert len(faces_at_pocket_z) == 1, (
            f"Pocket bottom face count at z={pocket_z}: expected 1, got {len(faces_at_pocket_z)}"
        )
    
        # Robust line-intersection checks:
        # (A) Through solid material column (outside pocket in X): should hit top and bottom faces at z=±H/2
        x_solid = (L / 2.0) - 0.05  # safely inside solid near +X side
        y_mid = 0.0
        faces_hit_solid = solid.facesIntersectedByLine((x_solid, y_mid, 0.0), (0, 0, 1))
        z_levels_solid = sorted({round(f.CenterOfBoundBox().z, 9) for f in faces_hit_solid})
        assert any(abs(z - round(H/2, 9)) < 1e-8 for z in z_levels_solid), (
            f"Solid-column line should hit top face at z={H/2}. Got z-levels: {z_levels_solid}"
        )
        assert any(abs(z - round(-H/2, 9)) < 1e-8 for z in z_levels_solid), (
            f"Solid-column line should hit bottom face at z={-H/2}. Got z-levels: {z_levels_solid}"
        )
    
        # (B) Through pocket region (x=0,y=0): should hit pocket bottom (z=H/2-cut_D) and bottom (z=-H/2),
        # and should NOT hit top face because that region is open.
        faces_hit_pocket = solid.facesIntersectedByLine((0.0, 0.0, H), (0, 0, -1))
        z_levels_pocket = sorted({round(f.CenterOfBoundBox().z, 9) for f in faces_hit_pocket})
        assert any(abs(z - round(pocket_z, 9)) < 1e-8 for z in z_levels_pocket), (
            f"Pocket-column line should hit pocket bottom at z={pocket_z}. Got z-levels: {z_levels_pocket}"
        )
        assert any(abs(z - round(-H/2, 9)) < 1e-8 for z in z_levels_pocket), (
            f"Pocket-column line should hit bottom face at z={-H/2}. Got z-levels: {z_levels_pocket}"
        )
        assert not any(abs(z - round(H/2, 9)) < 1e-8 for z in z_levels_pocket), (
            f"Pocket-column line should NOT hit top face at z={H/2} (open). Got z-levels: {z_levels_pocket}"
        )
    
        # Containment tests
        pocket_void_point = (0.0, 0.0, (H/2.0) - (cut_D/2.0))
        assert not solid.isInside(pocket_void_point, tolerance=1e-9), (
            f"Pocket void containment: expected point {pocket_void_point} to be outside solid"
        )
    
        side_material_point = (L/2.0 - 0.05, 0.0, H/2.0 - 0.05)
        assert solid.isInside(side_material_point, tolerance=1e-9), (
            f"Side material containment: expected point {side_material_point} to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00682073/gpt_generated.stl')
