import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm): short (Z), wide (Y), very long (X)
        L = 300.0  # length (X) - very long
        W = 80.0   # width  (Y) - wide
        H = 12.0   # height (Z) - short
    
        TOL = 1e-6
    
        # --- Step 1: Create rectangular prism (box) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        faces = result.faces().size()
        edges = result.edges().size()
        verts = result.vertices().size()
    
        print("[Step 1 - Rectangular prism] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f})")
        print(f"[Step 1 - Rectangular prism] Expected dims (L, W, H): ({L:.3f}, {W:.3f}, {H:.3f})")
        print(f"[Step 1 - Rectangular prism] Volume: {vol:.3f} ; Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Rectangular prism] Face/Edge/Vertex counts: {faces}/{edges}/{verts} ; Expected: 6/12/8")
        print("[Step 1 - Rectangular prism] " +
              ("PASS" if (abs(bb.xlen - L) < 1e-3 and abs(bb.ylen - W) < 1e-3 and abs(bb.zlen - H) < 1e-3
                         and abs(vol - expected_vol) / expected_vol < 1e-6 and faces == 6)
               else "MISMATCH: dimensions/volume/faces not as expected"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < 1e-3, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-3, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 1e-3, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        expected_vol = L * W * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks for a simple rectangular prism
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # "Short, wide, very long" ratio sanity checks
        assert L > W > H, f"Proportions: expected L > W > H, got L={L}, W={W}, H={H}"
        assert (L / H) >= 10.0, f"Very long vs short: expected L/H >= 10, got {L/H}"
        assert (W / H) >= 4.0, f"Wide vs short: expected W/H >= 4, got {W/H}"
    
        # Centered at origin for a centered=True box
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00007362/gpt_generated.stl')
