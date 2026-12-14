import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def _bb_info(wp: cq.Workplane):
        obj = wp.val()
        bb = obj.BoundingBox()
        return bb, obj
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        w = 20.0                # width
        L = 2.0 * w             # length is twice the width
        h = 10.0                # extrusion height
    
        # --- Step 1: Create 2D rectangle profile (centered on XY) ---
        profile = cq.Workplane("XY").rect(L, w)
    
        # --- Debug: Step 1 ---
        # NOTE: Before extrusion, this is not a solid. Bounding box is still useful; volume is not.
        bb1, obj1 = _bb_info(profile)
        print("[Step 1 - 2D profile] Created rectangle on XY (pre-extrude; not a solid yet)")
        print(f"[Step 1 - 2D profile] BoundingBox (mm): x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f} (expected ~ {L:.3f}, {w:.3f}, 0.000)")
        print(f"[Step 1 - 2D profile] Solids: {profile.solids().size()} (expected: 0)")
        print(f"[Step 1 - 2D profile] Faces selected: {profile.faces().size()} (informational; may be 0 prior to solid creation)")
        print(f"[Step 1 - 2D profile] Edges selected: {profile.edges().size()} (informational)")
        print(f"[Step 1 - 2D profile] Volume(): {obj1.Volume():.3f} (informational; may reflect area for planar geometry)")
        print(f"[Step 1 - 2D profile] PASS/MISMATCH: {'PASS' if (abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - w) < 1e-6 and bb1.zlen < 1e-6) else 'MISMATCH: profile bbox not L x w x ~0'}")
    
        # --- Step 2: Extrude profile to height h (create solid) ---
        result = profile.extrude(h)
    
        # --- Debug: Step 2 ---
        bb2, obj2 = _bb_info(result)
        expected_vol2 = L * w * h
        print("[Step 2 - Extrude] Extruded profile to a rectangular prism")
        print(f"[Step 2 - Extrude] BoundingBox (mm): x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f} (expected: {L:.3f}, {w:.3f}, {h:.3f})")
        print(f"[Step 2 - Extrude] Volume: {obj2.Volume():.3f} (expected: {expected_vol2:.3f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Extrude] PASS/MISMATCH: {'PASS' if (abs(bb2.xlen - L) < 1e-6 and abs(bb2.ylen - w) < 1e-6 and abs(bb2.zlen - h) < 1e-6) else 'MISMATCH: extrude dims not L x w x h'}")
    
        # --- Final object verification ---
        TOL = 1e-6
    
        bb, obj = _bb_info(result)
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.xlen - L) < TOL, f"Overall X (length): expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - w) < TOL, f"Overall Y (width): expected {w}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z (height): expected {h}, got {bb.zlen}"
        assert abs(bb.xlen - 2.0 * bb.ylen) < TOL, f"Length:Width ratio: expected 2:1, got {bb.xlen}:{bb.ylen}"
    
        expected_vol = L * w * h
        actual_vol = obj.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-9, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Rectangular prism should have exactly 6 faces
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00031181/gpt_generated.stl')
