import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def _bb_dims(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    
    def create_cad() -> cq.Workplane:
        # -------------------------
        # Parameters (units as given)
        # -------------------------
        b1 = 1.11043
        t1 = 0.55953
        h1 = 0.625913
        w1 = 1.0011
    
        b2 = 1.27908
        t2 = 0.619642
        h2 = 0.75
        w2 = 0.201835
    
        # Small overlap to ensure OCCT fuses solids in boolean union
        eps_overlap_x = 0.002  # ~0.18% of b1, visually negligible, makes a real overlap volume
    
        # -------------------------
        # Step 1: First right trapezoidal prism
        # -------------------------
        trap1 = (
            cq.Workplane("XY")
            .polyline([(0, 0), (b1, 0), (t1, h1), (0, h1)])
            .close()
            .extrude(w1)
        )
    
        # --- Debug: Step 1 ---
        s1 = trap1.val()
        bb1, (x1, y1, z1) = _bb_dims(s1)
        expected_vol1 = ((b1 + t1) / 2.0) * h1 * w1
        print("[Step 1 - Prism 1] BoundingBox (x,y,z): "
              f"{x1:.6f}, {y1:.6f}, {z1:.6f} (expected ~ {b1:.6f}, {h1:.6f}, {w1:.6f})")
        print(f"[Step 1 - Prism 1] Volume: {s1.Volume():.6f} (expected ~ {expected_vol1:.6f})")
        print(f"[Step 1 - Prism 1] Faces: {trap1.faces().size()} (expected: 6)")
        print("[Step 1 - Prism 1] " +
              ("PASS" if (abs(x1 - b1) < 5e-3 and abs(y1 - h1) < 5e-3 and abs(z1 - w1) < 5e-3) else
               "MISMATCH: dimensions not close to expected"))
    
        # -------------------------
        # Step 2: Second right trapezoidal prism (raw)
        # -------------------------
        trap2_raw = (
            cq.Workplane("XY")
            .polyline([(0, 0), (b2, 0), (t2, h2), (0, h2)])
            .close()
            .extrude(w2)
        )
    
        # --- Debug: Step 2 ---
        s2r = trap2_raw.val()
        bb2r, (x2r, y2r, z2r) = _bb_dims(s2r)
        expected_vol2 = ((b2 + t2) / 2.0) * h2 * w2
        print("[Step 2 - Prism 2 Raw] BoundingBox (x,y,z): "
              f"{x2r:.6f}, {y2r:.6f}, {z2r:.6f} (expected ~ {b2:.6f}, {h2:.6f}, {w2:.6f})")
        print(f"[Step 2 - Prism 2 Raw] Volume: {s2r.Volume():.6f} (expected ~ {expected_vol2:.6f})")
        print(f"[Step 2 - Prism 2 Raw] Faces: {trap2_raw.faces().size()} (expected: 6)")
        print("[Step 2 - Prism 2 Raw] " +
              ("PASS" if (abs(x2r - b2) < 5e-3 and abs(y2r - h2) < 5e-3 and abs(z2r - w2) < 5e-3) else
               "MISMATCH: dimensions not close to expected"))
    
        # -------------------------
        # Step 3: Position prism 2 on +X side of prism 1 with tiny overlap for union
        # -------------------------
        angle_deg = 0.0
        trap2_rot = trap2_raw.rotateAboutCenter((0, 0, 1), angle_deg)
    
        bb1_after = trap1.val().BoundingBox()
        bb2_rot = trap2_rot.val().BoundingBox()
    
        # External attachment would be dx_touch = bb1.xmax - bb2.xmin
        # Make it overlap slightly: shift left by eps_overlap_x
        dx = (bb1_after.xmax - bb2_rot.xmin) - eps_overlap_x
        dy = bb1_after.ymin - bb2_rot.ymin
        dz = bb1_after.zmin - bb2_rot.zmin
    
        trap2_pos = trap2_rot.translate((dx, dy, dz))
    
        # --- Debug: Step 3 ---
        s2p = trap2_pos.val()
        bb2p = s2p.BoundingBox()
        print("[Step 3 - Prism 2 Positioned] BB mins/maxs: "
              f"x[{bb2p.xmin:.6f},{bb2p.xmax:.6f}] "
              f"y[{bb2p.ymin:.6f},{bb2p.ymax:.6f}] "
              f"z[{bb2p.zmin:.6f},{bb2p.zmax:.6f}]")
        print(f"[Step 3 - Prism 2 Positioned] Touch/overlap check: prism1.xmax={bb1_after.xmax:.6f}, "
              f"prism2.xmin={bb2p.xmin:.6f}, overlap={bb1_after.xmax - bb2p.xmin:.6f} (expected ~ {eps_overlap_x:.6f})")
        print("[Step 3 - Prism 2 Positioned] " +
              ("PASS" if abs((bb1_after.xmax - bb2p.xmin) - eps_overlap_x) < 5e-4 else
               "MISMATCH: overlap amount not as expected"))
    
        # -------------------------
        # Step 4: Union (should fuse into one solid now)
        # -------------------------
        result = trap1.union(trap2_pos)
    
        # --- Debug: Step 4 ---
        solids = result.solids().size()
        s = result.val()
        bb, (xr, yr, zr) = _bb_dims(s)
        vol = s.Volume()
        expected_sum = expected_vol1 + expected_vol2
        print(f"[Step 4 - Union] Solids: {solids} (expected: 1 if fused)")
        print(f"[Step 4 - Union] BoundingBox (x,y,z): {xr:.6f}, {yr:.6f}, {zr:.6f}")
        print(f"[Step 4 - Union] Volume: {vol:.6f} (sum w/o overlap: {expected_sum:.6f})")
        print("[Step 4 - Union] " + ("PASS" if solids == 1 else "MISMATCH: still not fused"))
    
        # -------------------------
        # --- Final object verification ---
        # -------------------------
        final = result
        fs = final.val()
        fbb = fs.BoundingBox()
    
        assert final.solids().size() == 1, f"Expected 1 solid after union, got {final.solids().size()}"
    
        # Overall mins remain ~0 (prism2 is attached to the right, slightly overlapping)
        assert abs(fbb.xmin - 0.0) < 5e-3, f"Expected overall xmin ~ 0, got {fbb.xmin}"
        assert abs(fbb.ymin - 0.0) < 5e-3, f"Expected overall ymin ~ 0, got {fbb.ymin}"
        assert abs(fbb.zmin - 0.0) < 5e-3, f"Expected overall zmin ~ 0, got {fbb.zmin}"
    
        # Expected overall extents:
        # X = b1 + b2 - overlap
        expected_xlen = b1 + b2 - eps_overlap_x
        expected_ylen = max(h1, h2)
        expected_zlen = max(w1, w2)
    
        assert abs(fbb.xlen - expected_xlen) < 5e-3, f"Expected overall X length ~{expected_xlen}, got {fbb.xlen}"
        assert abs(fbb.ylen - expected_ylen) < 5e-3, f"Expected overall Y length ~{expected_ylen}, got {fbb.ylen}"
        assert abs(fbb.zlen - expected_zlen) < 5e-3, f"Expected overall Z length ~{expected_zlen}, got {fbb.zlen}"
    
        # Volume: should be close to sum; allow small reduction due to overlap
        actual_vol = fs.Volume()
        # The overlap volume is at most eps * max height * max width ~ very small; just enforce near-sum.
        rel_err = abs(actual_vol - expected_sum) / expected_sum
        assert rel_err < 0.01, f"Expected volume within 1% of {expected_sum}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # "substantially less extruded"
        assert w2 < 0.4 * w1, f"Expected w2 << w1; got w2={w2}, w1={w1}"
    
        # Some planar face at overall max X should exist
        assert final.faces(">X and %Plane").size() >= 1, "Expected at least one planar face at overall max X"
    
        return final
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00523882/gpt_generated.stl')
