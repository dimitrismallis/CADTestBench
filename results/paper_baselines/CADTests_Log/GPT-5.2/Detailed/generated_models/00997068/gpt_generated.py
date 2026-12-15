import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Interpret long dimension as X, short as Y (to make cutout feasible in X)
        X_len = 0.74801
        Y_wid = 0.00875
        Z_h   = 0.03125
    
        cut_wx = 0.1625
        cut_hy = 0.0125
        cut_left_from_left = 0.01875
    
        # --- Step 1: Base rectangular solid ---
        result = cq.Workplane("XY").rect(X_len, Y_wid).extrude(Z_h)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        exp_vol1 = X_len * Y_wid * Z_h
        print("[Step 1 - Base] BoundingBox:",
              f"xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print("[Step 1 - Base] Expected:",
              f"xlen={X_len:.6f}, ylen={Y_wid:.6f}, zlen={Z_h:.6f}")
        print(f"[Step 1 - Base] Volume: {vol1:.12f}, expected {exp_vol1:.12f}")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Base]",
              "PASS" if (abs(bb1.xlen - X_len) < 1e-6 and abs(bb1.ylen - Y_wid) < 1e-6 and abs(bb1.zlen - Z_h) < 1e-6)
              else "MISMATCH: base dimensions not as expected")
    
        # --- Step 2: Cutout placement (top face) ---
        base_xmin = -X_len / 2.0
        base_xmax =  X_len / 2.0
        base_ymin = -Y_wid / 2.0
        base_ymax =  Y_wid / 2.0
    
        cut_xmin = base_xmin + cut_left_from_left
        cut_xmax = cut_xmin + cut_wx
        cut_cx = (cut_xmin + cut_xmax) / 2.0
    
        cut_ymin = base_ymin
        cut_ymax = cut_ymin + cut_hy
        cut_cy = (cut_ymin + cut_ymax) / 2.0
    
        print("[Step 2 - Cutout setup] Cutout X range:",
              f"[{cut_xmin:.6f}, {cut_xmax:.6f}] vs base X range [{base_xmin:.6f}, {base_xmax:.6f}]")
        print("[Step 2 - Cutout setup] Cutout Y range:",
              f"[{cut_ymin:.6f}, {cut_ymax:.6f}] vs base Y range [{base_ymin:.6f}, {base_ymax:.6f}]")
        print("[Step 2 - Cutout setup]",
              "PASS" if (cut_xmin >= base_xmin - 1e-9 and cut_xmax <= base_xmax + 1e-9)
              else "MISMATCH: cutout does not fit within base in X")
        print("[Step 2 - Cutout setup]",
              "NOTE: cutout may extend beyond base in Y (given cut_hy > base Y_wid)"
              if cut_ymax > base_ymax + 1e-9 else "PASS: cutout fits within base in Y")
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_cx, cut_cy)
            .rect(cut_wx, cut_hy)
            .cutBlind(-Z_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
    
        effective_cut_hy = min(cut_hy, Y_wid)
        exp_removed = cut_wx * effective_cut_hy * Z_h
        exp_vol2 = exp_vol1 - exp_removed
    
        print("[Step 2 - Cutout] BoundingBox:",
              f"xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print("[Step 2 - Cutout] Expected overall dims unchanged:",
              f"xlen={X_len:.6f}, ylen={Y_wid:.6f}, zlen={Z_h:.6f}")
        print(f"[Step 2 - Cutout] Volume: {vol2:.12f}, expected {exp_vol2:.12f}")
        print(f"[Step 2 - Cutout] Expected removed volume (with Y intersection): {exp_removed:.12f}")
        print(f"[Step 2 - Cutout] Faces total: {result.faces().size()} (expected > 6 due to cut)")
        print(f"[Step 2 - Cutout] Solids selected (context-dependent): {result.solids().size()}")
        print("[Step 2 - Cutout]",
              "PASS" if result.faces().size() > 6 and vol2 < vol1
              else "MISMATCH: cutout did not remove material")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - X_len) < TOL, f"Overall X length: expected {X_len}, got {bb.xlen}"
        assert abs(bb.ylen - Y_wid) < TOL, f"Overall Y width: expected {Y_wid}, got {bb.ylen}"
        assert abs(bb.zlen - Z_h) < TOL, f"Overall Z height: expected {Z_h}, got {bb.zlen}"
    
        # Cut must have created extra faces
        assert result.faces().size() > 6, f"Faces after cut: expected > 6, got {result.faces().size()}"
    
        # Enforce X placement constraint
        assert cut_xmin >= base_xmin - 1e-9, f"Cutout xmin should be within base: cut_xmin={cut_xmin}, base_xmin={base_xmin}"
        assert cut_xmax <= base_xmax + 1e-9, f"Cutout xmax should be within base: cut_xmax={cut_xmax}, base_xmax={base_xmax}"
    
        actual_left_offset = cut_xmin - base_xmin
        assert abs(actual_left_offset - cut_left_from_left) < 1e-9, (
            f"Cutout left offset: expected {cut_left_from_left}, got {actual_left_offset}"
        )
    
        # Volume check using intersection-aware expected removal
        expected_vol = exp_vol2
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # Void check at a point within overlap region
        probe_y = (base_ymin + base_ymax) / 2.0
        solid = result.val()
        assert not solid.isInside((cut_cx, probe_y, Z_h/2.0), tolerance=1e-7), (
            "Cutout void check: expected probe point within cutout overlap to be outside solid."
        )
    
        # Point away from cut in X should remain inside
        safe_x = 0.0
        if safe_x >= cut_xmin - 1e-3 and safe_x <= cut_xmax + 1e-3:
            safe_x = base_xmax - 0.02
        assert solid.isInside((safe_x, 0.0, Z_h/2.0), tolerance=1e-7), (
            "Solid containment check: expected a point away from cutout to be inside solid."
        )
    
        # Basic sanity: positive volume
        assert solid.Volume() > 0, f"Solid volume should be > 0, got {solid.Volume()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997068/gpt_generated.stl')
