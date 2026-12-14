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
        # --- Parameters (as given) ---
        rect_L = 1.5
        rect_W = 0.55102
        rect_H = 0.08347
    
        right_S_given = 0.438776
        right_H_given = 0.280162
    
        left_S_given = 0.331633
        left_H = 0.127551
    
        # --- Enforce requested relationships ---
        right_S = right_S_given
        left_S = 0.5 * right_S          # ensures left area is 0.25 of right
        right_H = 2.0 * left_H          # ensures right height is 2x left
    
        # --- Step 1: Base rectangle prism (extrude from Z=0 upward) ---
        base = cq.Workplane("XY").box(rect_L, rect_W, rect_H, centered=(True, True, False))
    
        # --- Step 2: Right square prism attached at x = +rect_L/2 ---
        right = (
            cq.Workplane("XY")
            .center(rect_L / 2 + right_S / 2, 0)
            .box(right_S, right_S, right_H, centered=(True, True, False))
        )
    
        # --- Step 3: Left square prism attached at x = -rect_L/2 ---
        left = (
            cq.Workplane("XY")
            .center(-rect_L / 2 - left_S / 2, 0)
            .box(left_S, left_S, left_H, centered=(True, True, False))
        )
    
        # --- Step 4: Union ---
        result = base.union(right).union(left)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        exp_x = rect_L + right_S + left_S
        exp_y = max(rect_W, right_S, left_S)
        exp_z = max(rect_H, right_H, left_H)
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z height: expected {exp_z}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z minimum: expected 0.0, got {bb.zmin}"
    
        # Seam connectivity (ensure union is connected at the intended attach planes)
        eps = 1e-6
        seam_right_x = rect_L / 2
        seam_left_x = -rect_L / 2
        z_probe = rect_H / 2  # within base height
    
        for pt, msg in [
            ((seam_right_x + eps, 0, z_probe), "Right seam: +eps side should be inside"),
            ((seam_right_x - eps, 0, z_probe), "Right seam: -eps side should be inside"),
            ((seam_left_x + eps, 0, z_probe), "Left seam: +eps side should be inside"),
            ((seam_left_x - eps, 0, z_probe), "Left seam: -eps side should be inside"),
        ]:
            assert solid.isInside(pt, tolerance=1e-7), f"{msg}; point={pt} not inside"
    
        # Volume check
        exp_vol = rect_L * rect_W * rect_H + right_S * right_S * right_H + left_S * left_S * left_H
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 1e-3, f"Volume: expected {exp_vol}, got {got_vol}"
    
        # Relationship checks
        area_left = left_S * left_S
        area_right = right_S * right_S
        assert abs(area_left / area_right - 0.25) < 1e-9, (
            f"Area ratio: expected 0.25, got {area_left/area_right}"
        )
        assert abs(right_H / left_H - 2.0) < 1e-12, (
            f"Height ratio: expected 2.0, got {right_H/left_H}"
        )
    
        # All faces planar
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar faces, got total={result.faces().size()} "
            f"planar={result.faces('%Plane').size()}"
        )
    
        # Topology checks:
        # - bottoms are coplanar (z=0) and typically merge into 1 face
        # - tops are at 3 different heights -> should remain 3 faces with +Z normals
        top_faces = result.faces("+Z")
        bot_faces = result.faces("-Z")
        assert top_faces.size() == 3, f"Top (+Z) faces: expected 3 (different heights), got {top_faces.size()}"
        assert bot_faces.size() == 1, f"Bottom (-Z) faces: expected 1 (coplanar merged), got {bot_faces.size()}"
    
        # Symmetry in Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-8, f"Center of mass Y: expected ~0 due to symmetry, got {com.y}"
    
        # Traceability: enforced vs given (expected to differ for these two)
        assert abs(right_S - right_S_given) < 1e-12, f"Right square side: expected {right_S_given}, got {right_S}"
        assert abs(left_H - 0.127551) < 1e-12, f"Left square height: expected 0.127551, got {left_H}"
        assert abs(left_S - left_S_given) > 1e-3, (
            f"Left square side should differ from given to meet area constraint: given {left_S_given}, used {left_S}"
        )
        assert abs(right_H - right_H_given) > 1e-3, (
            f"Right square height should differ from given to meet 2x height constraint: given {right_H_given}, used {right_H}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00009529/gpt_generated.stl')
