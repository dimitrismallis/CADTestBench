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
        L = 120.0  # overall length in X (long)
        W = 30.0   # overall width in Y
        H = 20.0   # overall height in Z
    
        cut_L = L / 4.0          # 1/4 length
        cut_W = W                # same width
        cut_H = 3.0 * H / 4.0    # 3/4 height
    
        # --- Step 1: Base long rectangular prism ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cutout prism positioned on the right (+X) side ---
        # Keep it centered in Y, and centered in Z (doesn't matter for "from right side" requirement)
        # Right face of base is at x = +L/2.
        # If cutout is centered at x = +L/2, it spans from x=+L/2 - cut_L/2 to x=+L/2 + cut_L/2,
        # i.e. it removes a bite that reaches exactly to the right face.
        cutout = (
            cq.Workplane("XY")
            .center(L / 2.0, 0.0)
            .box(cut_L, cut_W, cut_H, centered=True)
        )
    
        # --- Step 3: Subtract cutout from base ---
        result = base.cut(cutout)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain the same as the original base (cut doesn't extend beyond)
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: base minus overlap volume.
        # Cutout overlaps fully in Y (same W), and in X spans half outside the base.
        # Overlap in X = cut_L/2 (from x=+L/2-cut_L/2 to x=+L/2) => length = cut_L/2
        # Overlap in Z = cut_H (cutout centered, entirely within +/-H/2 because cut_H=0.75H)
        overlap_x = cut_L / 2.0
        removed_vol = overlap_x * cut_W * cut_H
        base_vol = L * W * H
        expected_vol = base_vol - removed_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face count: a box has 6 faces; the side bite adds faces.
        # Deterministically, this results in 10 planar faces:
        # - original 6, but the +X face becomes smaller (still 1 face),
        # - plus 4 new planar faces from the notch (inner vertical face, inner top/bottom faces of notch, and inner side face),
        # total = 10 planar faces.
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar face count: expected 10, got {plane_faces}"
    
        # Ensure no cylindrical faces were created (pure prismatic cut)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Center of mass should shift toward -X because material removed on +X side
        com = cq.Shape.centerOfMass(solid)
        assert com.x < -TOL, f"Center of mass X shift: expected < 0, got {com.x}"
    
        # Verify that a point well inside the removed region is NOT inside the solid
        # Pick a point near the right face, within the overlap zone:
        test_pt_cut = (L/2.0 - overlap_x/2.0, 0.0, 0.0)  # center of the removed overlap region
        assert not solid.isInside(test_pt_cut, tolerance=1e-6), (
            f"Cutout presence: expected point {test_pt_cut} to be outside solid, but it is inside"
        )
    
        # Verify that a point on the left side remains inside
        test_pt_keep = (-L/2.0 + 5.0, 0.0, 0.0)
        assert solid.isInside(test_pt_keep, tolerance=1e-6), (
            f"Base material: expected point {test_pt_keep} to be inside solid, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00031637/gpt_generated.stl')
