import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (given) ---
        extrude_len = 0.75
        mid_length = 0.234841
        bottom_length = 0.11742
        mid_height = 0.280088  # provided but not directly used by the point set
        top_height = 0.204477
        bottom_height = 0.279461
        mid_shift = 0.004644
        bottom_shift = 0.002349
    
        # --- Derived 2D points (given definition) ---
        p_top = (0.0, top_height)
        p_mid_left = (-mid_length / 2.0 + mid_shift, 0.0)
        p_bot_left = (-bottom_length / 2.0 + bottom_shift, -bottom_height)
        p_bot_right = (bottom_length / 2.0 + bottom_shift, -bottom_height)
        p_mid_right = (mid_length / 2.0 + mid_shift, 0.0)
        pts = [p_top, p_mid_left, p_bot_left, p_bot_right, p_mid_right]
    
        # Expected spans directly from points
        expected_xmin = min(p[0] for p in pts)
        expected_xmax = max(p[0] for p in pts)
        expected_ymin = min(p[1] for p in pts)
        expected_ymax = max(p[1] for p in pts)
        exp_xlen = expected_xmax - expected_xmin
        exp_ylen = expected_ymax - expected_ymin
    
        # Polygon area (shoelace)
        area2 = 0.0
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            area2 += x1 * y2 - x2 * y1
        expected_area = abs(area2) / 2.0
    
        # Edge lengths (2D)
        bottom_edge_len = math.dist(p_bot_left, p_bot_right)
        edge_lengths = [math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
        shortest_edge = min(edge_lengths)
    
        # --- Step 1: Create a tiny-thickness solid from the pentagon to inspect bbox/area/volume ---
        # (Avoid calling .close() twice on different stack contents.)
        tiny_thk = 1e-4
        tiny = (
            cq.Workplane("XY")
            .moveTo(*p_top)
            .lineTo(*p_mid_left)
            .lineTo(*p_bot_left)
            .lineTo(*p_bot_right)
            .lineTo(*p_mid_right)
            .close()
            .extrude(tiny_thk)
        )
    
        # --- Debug: Step 1 ---
        tiny_solid = tiny.val()
        bb1 = tiny_solid.BoundingBox()
        expected_tiny_vol = expected_area * tiny_thk
    
        print("[Step 1 - Pentagon (tiny extrude for inspection)] Points:")
        print(f"  top={p_top}")
        print(f"  mid_left={p_mid_left}")
        print(f"  bot_left={p_bot_left}")
        print(f"  bot_right={p_bot_right}")
        print(f"  mid_right={p_mid_right}")
    
        print(f"[Step 1 - Pentagon] BoundingBox: xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - Pentagon] Expected bbox: xlen={exp_xlen:.6f}, ylen={exp_ylen:.6f}, zlen={tiny_thk:.6f}")
        print(f"[Step 1 - Pentagon] Volume: {tiny_solid.Volume():.12f} (expected ~ {expected_tiny_vol:.12f})")
        print(f"[Step 1 - Pentagon] Expected polygon area (shoelace): {expected_area:.12f}")
        print(f"[Step 1 - Pentagon] Bottom edge length: {bottom_edge_len:.6f} (expected bottom_length={bottom_length:.6f})")
        print(f"[Step 1 - Pentagon] Shortest edge (computed): {shortest_edge:.6f} (bottom edge should be shortest)")
        print(
            f"[Step 1 - Pentagon] "
            f"{'PASS' if abs(bb1.xlen-exp_xlen) < 1e-5 and abs(bb1.ylen-exp_ylen) < 1e-5 and abs(bb1.zlen-tiny_thk) < 1e-8 and abs(bottom_edge_len-bottom_length) < 1e-6 else 'MISMATCH: bbox or bottom edge length'}"
        )
    
        # --- Step 2: Extrude to form the 3D pentagonal prism ---
        result = (
            cq.Workplane("XY")
            .moveTo(*p_top)
            .lineTo(*p_mid_left)
            .lineTo(*p_bot_left)
            .lineTo(*p_bot_right)
            .lineTo(*p_mid_right)
            .close()
            .extrude(extrude_len)
        )
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol2 = solid.Volume()
        expected_vol2 = expected_area * extrude_len
    
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected bbox: xlen={exp_xlen:.6f}, ylen={exp_ylen:.6f}, zlen={extrude_len:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.12f} (expected area*extrude = {expected_vol2:.12f})")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected 7: 2 caps + 5 sides)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected 7)")
        print(
            f"[Step 2 - Extrude] "
            f"{'PASS' if abs(bb2.zlen-extrude_len) < 1e-6 and abs(vol2-expected_vol2)/max(expected_vol2,1e-12) < 1e-3 else 'MISMATCH: extrude height or volume'}"
        )
    
        # --- Final object verification ---
        TOL_BB = 1e-5
        TOL_LEN = 1e-6
        TOL_VOL_REL = 1e-3
    
        # Bounding box checks
        assert abs(bb2.xlen - exp_xlen) < TOL_BB, f"X span: expected {exp_xlen}, got {bb2.xlen}"
        assert abs(bb2.ylen - exp_ylen) < TOL_BB, f"Y span: expected {exp_ylen}, got {bb2.ylen}"
        assert abs(bb2.zlen - extrude_len) < TOL_BB, f"Extrude length (Z): expected {extrude_len}, got {bb2.zlen}"
    
        # Face checks for a pentagonal prism
        assert result.faces().size() == 7, f"Total faces: expected 7, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 7, f"Planar faces: expected 7, got {result.faces('%Plane').size()}"
    
        # Volume check (area * length)
        expected_vol = expected_area * extrude_len
        rel_err = abs(vol2 - expected_vol) / max(expected_vol, 1e-12)
        assert rel_err < TOL_VOL_REL, f"Volume: expected {expected_vol}, got {vol2} (rel err {rel_err})"
    
        # Bottom edge definition checks
        assert abs(bottom_edge_len - bottom_length) < TOL_LEN, f"Bottom edge length: expected {bottom_length}, got {bottom_edge_len}"
        assert abs(shortest_edge - bottom_edge_len) < 1e-9, f"Shortest edge: expected bottom edge {bottom_edge_len}, got {shortest_edge}"
    
        # "Almost two times the height of the pentagon" sanity check: compare to Y-span of point set
        pentagon_height = exp_ylen
        ratio = extrude_len / max(pentagon_height, 1e-12)
        assert 1.5 < ratio < 2.5, f"Extrude/height ratio: expected ~2, got {ratio} (extrude {extrude_len}, height {pentagon_height})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998398/gpt_generated.stl')
