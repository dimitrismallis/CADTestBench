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
        L = 160.0
        W = 24.0
        T = 6.0
    
        tab_len = L / 16.0
        tab_w = W
        tab_h = T / 3.0
    
        eps = 0.05  # small overlap to ensure boolean fusion (mm)
    
        # --- Step 1: Base long rectangle extruded ---
        base = cq.Workplane("XY").box(L, W, T, centered=True)
    
        # --- Step 2: Two tabs at centers of the short edges (±X), overlapping base slightly ---
        # Place tab so it slightly penetrates the base top face by eps to guarantee fusion.
        tab = (
            cq.Workplane("XY")
            .box(tab_len, tab_w, tab_h, centered=True)
            .translate((0, 0, (T / 2 + tab_h / 2 - eps)))
        )
        tab_pos = tab.translate((L / 2 + tab_len / 2, 0, 0))
        tab_neg = tab.translate((-(L / 2 + tab_len / 2), 0, 0))
    
        result = base.union(tab_pos).union(tab_neg)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.findSolid()
        bb = solid.BoundingBox()
    
        expected_x = L + 2 * tab_len
        expected_y = W
        expected_z = T + tab_h - eps  # because tab penetrates by eps, overall height reduces by eps
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y width: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z height: expected {expected_z}, got {bb.zlen}"
    
        cx = (bb.xmin + bb.xmax) / 2
        cy = (bb.ymin + bb.ymax) / 2
        assert abs(cx) < TOL, f"Bounding box center X: expected 0, got {cx}"
        assert abs(cy) < TOL, f"Bounding box center Y: expected 0, got {cy}"
    
        # Volume: base + 2*tabs - 2*(overlap volume)
        expected_vol = (L * W * T) + 2.0 * (tab_len * tab_w * tab_h) - 2.0 * (tab_len * tab_w * eps)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 2e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Ensure boolean produced a single solid
        # Use the solid extracted by findSolid, and also check the workplane solids selection
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # All faces planar
        nonplanar = result.faces("not(%Plane)").size()
        assert nonplanar == 0, f"Non-planar faces: expected 0, got {nonplanar}"
    
        # Face count should remain deterministic (still 16) for fused boxes with overlap
        face_count = result.faces().size()
        assert face_count == 16, f"Face count: expected 16, got {face_count}"
    
        # Topmost face Z check: base top at T/2, tab top at (T/2 - eps + tab_h)
        expected_top_z = (T / 2 - eps + tab_h)
        top_face = result.faces(">Z").val()
        top_z = top_face.CenterOfBoundBox().z
        assert abs(top_z - expected_top_z) < TOL, f"Top face Z: expected {expected_top_z}, got {top_z}"
    
        # Ensure material exists in the tab regions
        p1 = (L / 2 + tab_len / 2, 0, T / 2 - eps + tab_h / 2)
        p2 = (-(L / 2 + tab_len / 2), 0, T / 2 - eps + tab_h / 2)
        assert solid.isInside(p1, tolerance=1e-6), f"Inside check: expected point {p1} inside solid"
        assert solid.isInside(p2, tolerance=1e-6), f"Inside check: expected point {p2} inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00672272/gpt_generated.stl')
