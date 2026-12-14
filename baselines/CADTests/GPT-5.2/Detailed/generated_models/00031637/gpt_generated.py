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
        L = 1.05964
        W = 0.56859
        H = 0.26362
    
        cut_L = L / 4.0          # 1/4 of original length
        cut_H = 3.0 * H / 4.0    # 3/4 of original height
    
        # --- Step 1: Base long rectangular prism ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut-out prism from right side (flush to +X, same width, flush to +Z) ---
        # Desired removed region:
        #  x in [L/2 - cut_L, L/2]
        #  y in [-W/2, W/2]
        #  z in [H/2 - cut_H, H/2]
        # Center of that tool volume:
        cut_cx = (L / 2.0 - cut_L / 2.0)
        cut_cz = (H / 2.0 - cut_H / 2.0)
    
        cut_tool = (
            cq.Workplane("XY")
            .center(cut_cx, 0.0)
            .workplane(offset=cut_cz)
            .box(cut_L, W, cut_H, centered=True)
        )
    
        result = base.cut(cut_tool)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box must remain the base dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        # Volume check: base minus rectangular cut volume
        base_vol = L * W * H
        cut_vol = cut_L * W * cut_H
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Face type sanity: all faces planar
        n_faces = result.faces().size()
        n_planar = result.faces("%Plane").size()
        assert n_faces == n_planar, f"Planar faces: expected all planar; total faces {n_faces}, planar {n_planar}"
    
        # Correct deterministic face count for this notch:
        # 6 faces for a box, plus 2 new interior step faces (at x=L/2-cut_L and z=H/2-cut_H) = 8 total.
        assert n_faces == 8, f"Face count: expected 8 planar faces, got {n_faces}"
    
        # Center of mass must shift left (negative X) and down (negative Z) relative to full box center (0,0,0)
        com = cq.Shape.centerOfMass(solid)
        assert com.x < -TOL, f"COM X shift: expected negative due to right-side removal, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected ~0 by symmetry, got {com.y}"
        assert com.z < -TOL, f"COM Z shift: expected negative due to top removal, got {com.z}"
    
        # Point-inside checks:
        # A point well inside the removed notch volume should be outside the final solid.
        notch_test_pt = (L/2.0 - cut_L/2.0, 0.0, H/2.0 - cut_H/2.0)
        assert not solid.isInside(notch_test_pt, tolerance=1e-9), (
            f"Notch void check: expected point {notch_test_pt} to be outside solid, but it is inside"
        )
    
        # A point inside the remaining left-bottom bulk should still be inside.
        keep_test_pt = (-L/4.0, 0.0, -H/4.0)
        assert solid.isInside(keep_test_pt, tolerance=1e-9), (
            f"Material check: expected point {keep_test_pt} to be inside solid, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00031637/gpt_generated.stl')
