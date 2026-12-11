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
        # --- Parameters (units are treated as mm) ---
        base_len = 1.5
        base_wid = 0.153061
        base_h   = 0.918367
    
        tier_len = 1.43878
        tier_wid = 0.841837  # interpreted as the smaller rectangle's Y-size ("width")
        tier_h   = 0.229592
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=True)
    
        # --- Step 2: Upper tier on top face, centered, extruded upward ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(tier_len, tier_wid, centered=True)
            .extrude(tier_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = max(base_len, tier_len)
        expected_y = max(base_wid, tier_wid)
        expected_z = base_h + tier_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Placement checks in Z
        assert abs(bb.zmin - (-base_h / 2.0)) < TOL, f"zmin: expected {-base_h/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (base_h / 2.0 + tier_h)) < TOL, f"zmax: expected {base_h/2.0 + tier_h}, got {bb.zmax}"
    
        # Expected volume: base + tier (they touch on a face, no overlap volume)
        expected_vol = base_len * base_wid * base_h + tier_len * tier_wid * tier_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Exactly one top face (at zmax) and one bottom face (at zmin)
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top faces (>Z): expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom faces (<Z): expected 1, got {bot_faces}"
    
        # Check top face area equals tier footprint
        top_face = result.faces(">Z").val()
        expected_top_area = tier_len * tier_wid
        actual_top_area = top_face.Area()
        assert abs(actual_top_area - expected_top_area) < 5e-4, (
            f"Top face area: expected {expected_top_area}, got {actual_top_area}"
        )
    
        # Check bottom face area equals base footprint
        bot_face = result.faces("<Z").val()
        expected_bot_area = base_len * base_wid
        actual_bot_area = bot_face.Area()
        assert abs(actual_bot_area - expected_bot_area) < 5e-4, (
            f"Bottom face area: expected {expected_bot_area}, got {actual_bot_area}"
        )
    
        # Symmetry: center of mass should lie on X=0, Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM x: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"COM y: expected 0, got {com.y}"
    
        # Inside/outside sanity checks
        assert solid.isInside((0, 0, 0), tolerance=1e-9), "Point (0,0,0) expected inside solid, got outside"
        z_in_tier = base_h / 2.0 + tier_h * 0.8
        assert solid.isInside((0, 0, z_in_tier), tolerance=1e-9), (
            f"Point (0,0,{z_in_tier}) expected inside tier, got outside"
        )
        assert not solid.isInside((0, expected_y / 2.0 + 0.01, 0), tolerance=1e-9), (
            "Point outside in +Y expected outside, got inside"
        )
    
        # Planar faces should be all faces; count is allowed to vary with relative footprint sizes,
        # but must be >= 10 for a two-tier step and should match actual result deterministically here.
        plane_faces = result.faces("%PLANE").size()
        all_faces = result.faces().size()
        assert plane_faces == all_faces, f"All faces planar: expected {all_faces}, got planar {plane_faces}"
        assert plane_faces == 14, f"Planar face count: expected 14 for this footprint relation, got {plane_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997852/gpt_generated.stl')
