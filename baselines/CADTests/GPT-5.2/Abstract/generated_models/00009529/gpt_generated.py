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
        W = 30.0
        L = 90.0  # ~3x width
        H_base = 10.0
    
        s_right = 20.0
        s_left = 10.0
    
        h_left = 6.0
        h_right = 2.0 * h_left  # 12
    
        # Small in-plane overlap to encourage fusing at the interface
        eps = 0.2  # mm
    
        # --- Step 1: Base extruded rectangle (centered at origin) ---
        base = cq.Workplane("XY").box(L, W, H_base, centered=True)
    
        # --- Step 2: Left extruded square (connected to left edge) ---
        left_center_x = -L / 2 - s_left / 2 + eps / 2
        left_sq = (
            cq.Workplane("XY")
            .center(left_center_x, 0)
            .rect(s_left, s_left)
            .extrude(h_left)
            # place so its bottom sits on the top of base at z=+H_base/2 (touching in Z)
            .translate((0, 0, H_base / 2))
        )
    
        # --- Step 3: Right extruded square (connected to right edge) ---
        right_center_x = L / 2 + s_right / 2 - eps / 2
        right_sq = (
            cq.Workplane("XY")
            .center(right_center_x, 0)
            .rect(s_right, s_right)
            .extrude(h_right)
            .translate((0, 0, H_base / 2))
        )
    
        result = base.union(left_sq).union(right_sq)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: shifting each square center inward by eps/2 reduces total X by eps
        expected_xlen = (L + s_left + s_right) - eps
        expected_ylen = max(W, s_right)
        expected_zlen = H_base + h_right
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Base ratio
        ratio = L / W
        assert abs(ratio - 3.0) < 1e-9, f"Base L/W ratio: expected 3.0, got {ratio}"
    
        # Intended relationships
        rect_area = L * W
        a_r = s_right * s_right
        a_l = s_left * s_left
        assert a_r < rect_area and a_l < rect_area, (
            f"Square top areas < rectangle top area: rect={rect_area}, right={a_r}, left={a_l}"
        )
        assert abs(a_l - 0.25 * a_r) < 1e-9, f"Left square area: expected 0.25*{a_r}={0.25*a_r}, got {a_l}"
        assert abs(h_right - 2.0 * h_left) < 1e-9, f"Extrude heights: expected right=2*left={2*h_left}, got {h_right}"
    
        # Expect one solid (CadQuery/OCCT often fuses even with near-coincident overlap in X)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume: squares sit on top of base (no volumetric overlap in Z), so union volume is the sum
        expected_vol = (L * W * H_base) + (s_left * s_left * h_left) + (s_right * s_right * h_right)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Connectivity: points at the base side planes on the top surface should be inside (on boundary is acceptable)
        # Use a tiny offset upward into the square to avoid boundary ambiguity.
        z_probe_left = H_base / 2 + 0.1
        z_probe_right = H_base / 2 + 0.1
        assert solid.isInside((-L/2, 0, z_probe_left), tolerance=1e-6), (
            "Left connection: expected point just above top of base at x=-L/2 to be inside solid, got outside"
        )
        assert solid.isInside((L/2, 0, z_probe_right), tolerance=1e-6), (
            "Right connection: expected point just above top of base at x=+L/2 to be inside solid, got outside"
        )
    
        # No cylindrical faces
        cyl_count = result.faces("%CYLINDER").size()
        assert cyl_count == 0, f"Cylindrical faces: expected 0, got {cyl_count}"
    
        # Planar faces: for 3 separate touching solids would be 18; for a true fused solid would be 14.
        # Since we asserted 1 solid, expect 14 planar faces.
        plane_count = result.faces("%PLANE").size()
        assert plane_count == 14, f"Planar faces: expected 14, got {plane_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00009529/gpt_generated.stl')
