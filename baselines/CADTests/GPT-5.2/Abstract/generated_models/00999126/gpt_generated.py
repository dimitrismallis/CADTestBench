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
        # --- Parameters (mm) ---
        H = 20.0
        W = 3.0 * H
        T = 4.0
    
        notch_h = 10.0
        right_len = 5.0
        left_len = 3.0 * right_len
    
        assert notch_h < H, "notch_h must be smaller than plate height"
        assert left_len < W and right_len < W, "notch lengths must be smaller than plate width"
    
        # Notch centers (absolute)
        xL_center = -W / 2 + left_len / 2
        xR_center = W / 2 - right_len / 2
    
        # --- Build single sketch, extrude ---
        sk = (
            cq.Sketch()
            .rect(W, H)  # outer profile
            .rect(left_len, notch_h, mode="s").moved(x=xL_center, y=0)   # left cutout
            .rect(right_len, notch_h, mode="s").moved(x=xR_center, y=0)  # right cutout
        )
        result = cq.Workplane("XY").placeSketch(sk).extrude(T)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - W) < TOL, f"Overall X: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z: expected {T}, got {bb.zlen}"
    
        outer_vol = W * H * T
        expected_vol = outer_vol - (left_len * notch_h * T) - (right_len * notch_h * T)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        plane_faces = result.faces("%Plane").size()
        all_faces = result.faces().size()
        assert plane_faces == all_faces, f"Planar faces: expected all planar; planar={plane_faces}, total={all_faces}"
    
        # With 2 side-notches: total faces should be 14 (see prior reasoning)
        assert all_faces == 14, f"Face count: expected 14, got {all_faces}"
    
        vertical_faces = result.faces("#Z").size()
        assert vertical_faces == 12, f"Vertical faces (#Z): expected 12, got {vertical_faces}"
    
        # Identify notch back faces using their unique area = notch_h * T, and x-position
        target_back_area = notch_h * T
        vfaces = result.faces("#Z").vals()
    
        def pick_back_face(expected_x: float) -> float:
            # Filter faces whose area matches the notch back face area (within tolerance)
            candidates = []
            for f in vfaces:
                a = f.Area()
                cx = f.CenterOfBoundBox().x
                if abs(a - target_back_area) < 1e-3 and abs(cx - expected_x) < 5.0:  # loose x gate
                    candidates.append((abs(cx - expected_x), cx, a))
            assert len(candidates) >= 1, (
                f"Back-face candidates: expected at least 1 near x={expected_x} with area~{target_back_area}, got 0"
            )
            # Choose closest in x
            candidates.sort(key=lambda t: t[0])
            return candidates[0][1]
    
        exp_left_back_x = -W/2 + left_len
        exp_right_back_x = W/2 - right_len
    
        left_back_x = pick_back_face(exp_left_back_x)
        right_back_x = pick_back_face(exp_right_back_x)
    
        assert abs(left_back_x - exp_left_back_x) < TOL, (
            f"Left notch back-face x: expected {exp_left_back_x}, got {left_back_x}"
        )
        assert abs(right_back_x - exp_right_back_x) < TOL, (
            f"Right notch back-face x: expected {exp_right_back_x}, got {right_back_x}"
        )
    
        actual_left_len = left_back_x - (-W/2)
        actual_right_len = (W/2) - right_back_x
        assert abs(actual_left_len - left_len) < TOL, (
            f"Left notch length: expected {left_len}, got {actual_left_len}"
        )
        assert abs(actual_right_len - right_len) < TOL, (
            f"Right notch length: expected {right_len}, got {actual_right_len}"
        )
        assert abs(actual_left_len / actual_right_len - 3.0) < 1e-6, (
            f"Notch length ratio: expected 3.0, got {actual_left_len / actual_right_len}"
        )
    
        # Inside/outside checks at mid-thickness (extrude default is centered about XY => z=0 mid-plane)
        zmid = 0.0
        assert solid.isInside((0, 0, zmid), tolerance=1e-6), "Center point expected inside solid, but is outside"
        assert not solid.isInside((-W/2 + left_len/2, 0, zmid), tolerance=1e-6), (
            "Left notch point expected outside, but is inside"
        )
        assert not solid.isInside((W/2 - right_len/2, 0, zmid), tolerance=1e-6), (
            "Right notch point expected outside, but is inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00999126/gpt_generated.stl')
