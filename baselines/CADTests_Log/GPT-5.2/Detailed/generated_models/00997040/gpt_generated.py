import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------
        # Parameters (units as given)
        # -----------------------
        L = 0.75          # thin rectangle length (X)
        h = 0.0018        # thin rectangle height (Y)
        w = 0.042         # referenced "width" used for proportions
        s1 = 0.021        # first square side (~half of width)
        s2 = 0.0192       # second square side (slightly smaller)
        depth = 0.84      # extrusion depth (~20 * width = 20 * 0.042)
    
        # Derived placement
        x1_left = L - s1
        x1_right = L
        y1_bot = h
        y1_top = h + s1
    
        x2_left = L - s2
        x2_right = L
        y2_bot = y1_top
        y2_top = y1_top + s2
    
        # -----------------------
        # Step 1: Create a single closed side profile wire
        # -----------------------
        pts = [
            (0.0, 0.0),
            (L, 0.0),
            (L, h),
            (L, y1_top),
            (L, y2_top),
            (x2_left, y2_top),
            (x2_left, y2_bot),
            (x1_left, y1_top),
            (x1_left, h),
            (0.0, h),
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .lineTo(*pts[5])
            .lineTo(*pts[6])
            .lineTo(*pts[7])
            .lineTo(*pts[8])
            .lineTo(*pts[9])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_shape = profile.val()
        bb_w = wire_shape.BoundingBox()
        print("[Step 1 - Profile wire] BoundingBox (wire): "
              f"xlen={bb_w.xlen:.6f}, ylen={bb_w.ylen:.6f}, zlen={bb_w.zlen:.6f}")
        exp_x = L
        exp_y = y2_top
        print(f"[Step 1 - Profile wire] Expected extents: x≈{exp_x:.6f}, y≈{exp_y:.6f}, z≈0")
        print(f"[Step 1 - Profile wire] Edges (wire selection): {profile.edges().size()} (expected: 10)")
        pass_dims = (abs(bb_w.xlen - exp_x) < 1e-6) and (abs(bb_w.ylen - exp_y) < 1e-6)
        print(f"[Step 1 - Profile wire] {'PASS' if pass_dims else 'MISMATCH: profile extents unexpected'}")
    
        # -----------------------
        # Step 2: Extrude the closed profile to depth
        # (Do NOT call .close() again; it is already closed.)
        # -----------------------
        solid = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        solid_shape = solid.val()
        bb = solid_shape.BoundingBox()
        vol = solid_shape.Volume()
        print("[Step 2 - Extrude] BoundingBox (solid): "
              f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected: x≈{L:.6f}, y≈{y2_top:.6f}, z≈{depth:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.9f}")
        print(f"[Step 2 - Extrude] Solids: {solid.solids().size()} (expected: 1)")
        print(f"[Step 2 - Extrude] Faces: {solid.faces().size()} (informational)")
        pass_bb = (abs(bb.xlen - L) < 1e-6) and (abs(bb.ylen - y2_top) < 1e-6) and (abs(bb.zlen - depth) < 1e-6)
        print(f"[Step 2 - Extrude] {'PASS' if pass_bb else 'MISMATCH: extrude bounding box unexpected'}")
    
        # -----------------------
        # Final object verification
        # -----------------------
        TOL = 1e-6
    
        bb = solid.val().BoundingBox()
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - y2_top) < TOL, f"Y height: expected {y2_top}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Extrusion depth (Z): expected {depth}, got {bb.zlen}"
    
        assert solid.solids().size() == 1, f"Solids: expected 1, got {solid.solids().size()}"
    
        area_expected = (L * h) + (s1 * s1) + (s2 * s2)
        vol_expected = area_expected * depth
        vol_actual = solid.val().Volume()
        rel_err = abs(vol_actual - vol_expected) / vol_expected if vol_expected != 0 else 0.0
        assert rel_err < 0.01, f"Volume: expected ~{vol_expected}, got {vol_actual} (rel err {rel_err:.4f})"
    
        assert solid.faces().size() >= 8, f"Faces: expected >= 8, got {solid.faces().size()}"
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997040/gpt_generated.stl')
