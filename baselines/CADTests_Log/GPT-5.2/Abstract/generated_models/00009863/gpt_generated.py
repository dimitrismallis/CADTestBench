import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm) - "short, wide, and long"
        L = 120.0  # length (X) - long
        W = 60.0   # width  (Y) - wide
        H = 10.0   # height (Z) - short
    
        # --- Step 1: Create rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        faces_cnt = result.faces().size()
        edges_cnt = result.edges().size()
        verts_cnt = result.vertices().size()
    
        print("[Step 1 - Rectangular prism] BoundingBox (mm): "
              f"x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} | expected {L:.2f}, {W:.2f}, {H:.2f}")
        print(f"[Step 1 - Rectangular prism] Volume (mm^3): {vol:.2f} | expected {expected_vol:.2f}")
        print(f"[Step 1 - Rectangular prism] Faces/Edges/Vertices: {faces_cnt}/{edges_cnt}/{verts_cnt} | expected 6/12/8")
        print("[Step 1 - Rectangular prism] "
              f"{'PASS' if (abs(bb.xlen - L) < 1e-6 and abs(bb.ylen - W) < 1e-6 and abs(bb.zlen - H) < 1e-6) else 'MISMATCH: dimensions wrong'}")
        print("[Step 1 - Rectangular prism] "
              f"{'PASS' if (abs(vol - expected_vol) / expected_vol < 1e-9) else 'MISMATCH: volume wrong'}")
        print("[Step 1 - Rectangular prism] "
              f"{'PASS' if (faces_cnt == 6 and edges_cnt == 12 and verts_cnt == 8) else 'MISMATCH: topology counts wrong'}")
        print("[Step 1 - Rectangular prism] Proportions check (short/wide/long): "
              f"L/H={L/H:.2f}, W/H={W/H:.2f}, L/W={L/W:.2f} | (expect L,H and W,H ratios >> 1)")
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # Basic topology for a box
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Volume
        expected_vol = L * W * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Qualitative proportions: "short, wide, and long"
        assert H < W, f"Proportion: expected short height (H < W). Got H={H}, W={W}"
        assert H < L, f"Proportion: expected short height (H < L). Got H={H}, L={L}"
        assert L > W, f"Proportion: expected length > width. Got L={L}, W={W}"
    
        # Centered at origin (since centered=True)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00009863/gpt_generated.stl')
