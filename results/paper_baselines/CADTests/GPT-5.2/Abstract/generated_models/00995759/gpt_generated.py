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
        L = 80.0   # rectangle length (X) - longer side
        W = 40.0   # rectangle width  (Y)
        H = 20.0   # extrusion height (Z)
    
        # Semi-circular cutout parameters
        r = 15.0                 # radius of semicircle
        cut_depth = H            # cut through entire height
    
        # --- Step 1: Sketch rectangle on XY and extrude to a solid block ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: On the top face, sketch semicircle with flat edge on long side ---
        # Place diameter along X (long side). The semicircle bulges toward +Y.
        # The flat edge lies along the line y=0 on the sketch plane.
        cut_profile = (
            result.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .moveTo(-r, 0)
            .threePointArc((0, r), (r, 0))
            .close()
        )
    
        # --- Step 3: Negatively extrude (cut) this semicircle into the block ---
        result = cut_profile.cutBlind(-cut_depth)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box should remain the original block size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Expect a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume: block minus half-cylinder (radius r, height H)
        expected_vol = (L * W * H) - (0.5 * math.pi * r * r * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # Cylindrical faces: exactly 1 (the semi-cylindrical cut wall)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (cutout wall), got {cyl_faces}"
    
        # Planar faces: bottom, top (with edge removed), two X side faces, two Y side faces, and pocket bottom => 7 planar faces
        # (The top face remains planar despite the cutout boundary.)
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces == 7, f"Planar faces: expected 7, got {plane_faces}"
    
        # Cutout existence checks using point containment:
        # Point near the center of the intended cut volume should be empty (outside solid).
        assert not solid.isInside((0, r * 0.5, H * 0.5), tolerance=1e-6), (
            "Cutout void check: expected point inside cutout to be outside the solid, but it is inside."
        )
        # Point symmetric on -Y side should remain solid.
        assert solid.isInside((0, -r * 0.5, H * 0.5), tolerance=1e-6), (
            "Material check: expected point in uncut region to be inside the solid, but it is outside."
        )
    
        # Symmetry: cut is centered in X, so center of mass should have x ~ 0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00995759/gpt_generated.stl')
