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
        # --- Parameters (units as provided) ---
        L = 0.75      # length (X)
        W = 0.5       # width  (Y)
        H = 0.375     # height (Z)
    
        req_cut_d = 0.5357
        req_cut_r = req_cut_d / 2.0
    
        # Clamp radius to fit within available height on the side face (Z extent)
        cut_r = min(req_cut_r, (H / 2.0) - 1e-4)
    
        # Pocket depth along X (from +X face into the block), keep some material to avoid splitting
        cut_depth = L * 0.6
    
        # --- Step 1: Sketch rectangle and extrude to create base block ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Sketch a centered semi-circle on the +X face and cut a pocket ---
        # Workplane is YZ; first coordinate is Y, second is Z.
        # Build a symmetric semicircle about Y=0 with flat edge on the face at Z=0 line in WP coords:
        # start at (y=-r, z=0) -> arc to (y=+r, z=0) passing through (y=0, z=-r), then close with a straight line (the diameter).
        result = (
            result
            .faces(">X")
            .workplane(centerOption="CenterOfMass")
            .moveTo(-cut_r, 0)
            .threePointArc((0, -cut_r), (cut_r, 0))
            .lineTo(-cut_r, 0)
            .close()
            .cutBlind(-cut_depth)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain the original block dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Must be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check: base block minus half-cylinder pocket (radius=cut_r, length=cut_depth)
        base_vol = L * W * H
        cut_vol = 0.5 * math.pi * (cut_r ** 2) * cut_depth
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, (
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f} "
            f"(relative error {rel_err:.4%})"
        )
    
        # Cylindrical face from the semicylindrical pocket wall
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1 (pocket wall), got {cyl_faces}"
    
        # Probe along X through pocket center should hit internal pocket faces too
        probe_point = (L / 2.0 + 1e-4, 0.0, 0.0)  # aligned with pocket symmetry plane (Z=0 in world is mid-height since block centered)
        hits = solid.facesIntersectedByLine(probe_point, (-1, 0, 0))
        assert len(hits) >= 3, f"Pocket probe intersections: expected >= 3 faces hit, got {len(hits)}"
    
        # Center of mass: Y should remain ~0 due to symmetry; Z also ~0; X shifts negative
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 2e-3, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z) < 2e-3, f"Center of mass Z: expected ~0, got {com.z}"
        assert com.x < 0.0, f"Center of mass X: expected < 0 due to pocket on +X side, got {com.x}"
    
        # Radius clamp sanity
        assert cut_r <= req_cut_r + 1e-9, f"Cut radius clamp: expected <= {req_cut_r}, got {cut_r}"
        assert cut_r > 0, f"Cut radius: expected > 0, got {cut_r}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00995759/gpt_generated.stl')
