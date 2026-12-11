import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(obj):
        bb = obj.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (mm)
        # -----------------------------
        L = 160.0      # base length (X) - "long"
        W = 20.0       # base width (Y)
        H = 6.0        # base extrusion thickness (Z) - "small amount"
    
        tab_len = L / 16.0          # "1/16 length"
        tab_w = W                   # "same width"
        tab_h = H / 3.0             # "1/3 the extrusion as the rectangle"
    
        tol = 1e-3
    
        # -----------------------------
        # Step 1: Base long rectangle extruded
        # -----------------------------
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        base = result.val()
        bb, (xlen, ylen, zlen) = _bb_info(base)
        expected_vol = L * W * H
        print("[Step 1 - Base] BoundingBox (x,y,z): "
              f"{xlen:.3f}, {ylen:.3f}, {zlen:.3f} | expected: {L:.3f}, {W:.3f}, {H:.3f}")
        print(f"[Step 1 - Base] Volume: {base.Volume():.3f} | expected: {expected_vol:.3f}")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} | expected: 6")
        print("[Step 1 - Base] " + ("PASS" if (abs(xlen - L) < tol and abs(ylen - W) < tol and abs(zlen - H) < tol)
                                    else "MISMATCH: base dimensions"))
    
        # -----------------------------
        # Step 2: Add two square tabs connected to centers of short edges
        # - Tabs sit on top face (>Z) and extend out beyond each short edge by half their length
        # - Each tab footprint: tab_len (X) by tab_w (Y), centered at x=±L/2, y=0
        # -----------------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(L/2.0, 0.0), (-L/2.0, 0.0)])
            .rect(tab_len, tab_w)
            .extrude(tab_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2, (xlen2, ylen2, zlen2) = _bb_info(solid2)
        expected_x = L + tab_len           # tabs extend out by tab_len/2 on both ends
        expected_y = W                     # tabs are same width as base
        expected_z = H + tab_h             # tabs on top
        expected_vol2 = expected_vol + 2.0 * (tab_len * tab_w * tab_h)
    
        print("[Step 2 - Tabs] BoundingBox (x,y,z): "
              f"{xlen2:.3f}, {ylen2:.3f}, {zlen2:.3f} | expected: {expected_x:.3f}, {expected_y:.3f}, {expected_z:.3f}")
        print(f"[Step 2 - Tabs] Volume: {solid2.Volume():.3f} | expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Tabs] Faces: {result.faces().size()} | expected: > 6")
        print("[Step 2 - Tabs] " + ("PASS" if (abs(xlen2 - expected_x) < tol and abs(ylen2 - expected_y) < tol and abs(zlen2 - expected_z) < tol)
                                    else "MISMATCH: overall dimensions after tabs"))
    
        # -----------------------------
        # Final object verification
        # -----------------------------
        final = result.val()
        bbF, (xF, yF, zF) = _bb_info(final)
    
        # Overall dimensions
        assert abs(xF - expected_x) < 0.05, f"Overall X length: expected {expected_x}, got {xF}"
        assert abs(yF - expected_y) < 0.05, f"Overall Y width: expected {expected_y}, got {yF}"
        assert abs(zF - expected_z) < 0.05, f"Overall Z height: expected {expected_z}, got {zF}"
    
        # Base should still start at z=0 and end at z=H (since we extruded upward from XY)
        assert abs(bbF.zmin - 0.0) < 0.05, f"zmin: expected 0, got {bbF.zmin}"
        assert abs(bbF.zmax - (H + tab_h)) < 0.05, f"zmax: expected {H + tab_h}, got {bbF.zmax}"
    
        # Volume check (no overlaps beyond shared face; union should be additive)
        vF = final.Volume()
        assert abs(vF - expected_vol2) / expected_vol2 < 1e-3, f"Volume: expected {expected_vol2}, got {vF}"
    
        # Shape sanity
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert result.faces().size() >= 10, f"Expected at least 10 faces after adding tabs, got {result.faces().size()}"
    
        # Connectivity / placement sanity: should have planar faces at max X and min X (ends of tabs),
        # and overall x-extents should be symmetric about 0.
        assert abs(bbF.xmax + bbF.xmin) < 0.05, f"X symmetry about origin: expected xmin=-xmax, got xmin={bbF.xmin}, xmax={bbF.xmax}"
        assert abs(cq.Shape.centerOfMass(final).y) < 0.05, f"Center of mass Y: expected ~0, got {cq.Shape.centerOfMass(final).y}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672272/gpt_generated.stl')
