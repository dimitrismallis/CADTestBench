import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # ---- Parameters (meters given; convert to mm for CadQuery) ----
        base_w_m = 0.767871
        top_w_m = 1.04978
        height_m = 0.576632
        length_m = 0.012814
    
        base_w = base_w_m * 1000.0
        top_w = top_w_m * 1000.0
        trap_h = height_m * 1000.0
        length = length_m * 1000.0
    
        # Rotation for "proper orientation" (explicit choice)
        # Rotate 90° about X so the prism thickness (extrude direction) goes from +Z to +Y
        rot_axis_start = (0, 0, 0)
        rot_axis_end = (1, 0, 0)
        rot_deg = 90.0
    
        # Additional translation adjustments (not numerically specified in prompt)
        # Interpreted as final placement offset *after* centering/orientation.
        tx, ty, tz = (0.0, 0.0, 0.0)
    
        # --- Step 1: 2D trapezoid profile on XY (centered, isosceles) ---
        hw_b = base_w / 2.0
        hw_t = top_w / 2.0
        y_bot = -trap_h / 2.0
        y_top = +trap_h / 2.0
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-hw_b, y_bot)
            .lineTo(hw_b, y_bot)
            .lineTo(hw_t, y_top)
            .lineTo(-hw_t, y_top)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        bb1 = wire.BoundingBox()
        print(f"[Step 1 - Trapezoid profile] BB (wire): xlen={bb1.xlen:.3f} ylen={bb1.ylen:.3f} zlen={bb1.zlen:.3f}")
        print(f"[Step 1 - Trapezoid profile] Expected: xlen={top_w:.3f}, ylen={trap_h:.3f}, zlen~0")
        print(f"[Step 1 - Trapezoid profile] Stack size: {profile.size()} (expected: 1 wire)")
        ok1 = (abs(bb1.ylen - trap_h) < 1e-6) and (abs(bb1.xlen - top_w) < 1e-6)
        print(f"[Step 1 - Trapezoid profile] {'PASS' if ok1 else 'MISMATCH: profile extents not as expected'}")
    
        # --- Step 2: Extrude to prism (length along +Z initially, NOT centered) ---
        solid0 = profile.extrude(length)
    
        # --- Debug: Step 2 ---
        s0 = solid0.val()
        bb2 = s0.BoundingBox()
        vol2 = s0.Volume()
        area_trap = (base_w + top_w) / 2.0 * trap_h
        expected_vol2 = area_trap * length
        print(f"[Step 2 - Extrude] BB: xlen={bb2.xlen:.3f} ylen={bb2.ylen:.3f} zlen={bb2.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected: xlen={top_w:.3f}, ylen={trap_h:.3f}, zlen={length:.3f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.3f} expected~{expected_vol2:.3f}")
        print(f"[Step 2 - Extrude] Faces: {solid0.faces().size()} (expected: 6)")
        ok2 = (abs(bb2.zlen - length) < 1e-6) and (solid0.faces().size() == 6)
        print(f"[Step 2 - Extrude] {'PASS' if ok2 else 'MISMATCH: extrusion dimensions/faces not as expected'}")
    
        # --- Step 3: Rotate for orientation (about X axis by +90°) ---
        solid1 = solid0.rotate(rot_axis_start, rot_axis_end, rot_deg)
    
        # --- Debug: Step 3 ---
        s1 = solid1.val()
        bb3 = s1.BoundingBox()
        vol3 = s1.Volume()
        cen3 = s1.Center()
        print(f"[Step 3 - Rotate] Rotation: axis X, deg={rot_deg}")
        print(f"[Step 3 - Rotate] BB: xlen={bb3.xlen:.3f} ylen={bb3.ylen:.3f} zlen={bb3.zlen:.3f}")
        print(f"[Step 3 - Rotate] Expected: xlen={top_w:.3f}, ylen={length:.3f}, zlen={trap_h:.3f}")
        print(f"[Step 3 - Rotate] Volume: {vol3:.3f} expected~{expected_vol2:.3f} (should be unchanged)")
        print(f"[Step 3 - Rotate] BB-Center: ({cen3.x:.3f}, {cen3.y:.3f}, {cen3.z:.3f}) (note: not necessarily 0 due to non-centered extrude)")
        ok3 = (abs(vol3 - expected_vol2) / expected_vol2 < 1e-9)
        print(f"[Step 3 - Rotate] {'PASS' if ok3 else 'MISMATCH: volume changed after rotation'}")
    
        # --- Step 4: Center the rotated solid (by bounding box center), then apply translation adjustments ---
        # We interpret "centered" as: bounding-box center at origin before final placement offset.
        cen = solid1.val().Center()
        solid2 = solid1.translate((-cen.x, -cen.y, -cen.z))
    
        # Apply user translation offset (currently no-op)
        result = solid2.translate((tx, ty, tz))
    
        # --- Debug: Step 4 ---
        s2 = result.val()
        bb4 = s2.BoundingBox()
        cen4 = s2.Center()
        print(f"[Step 4 - Center+Translate] Recentering shift: ({-cen.x:.3f}, {-cen.y:.3f}, {-cen.z:.3f})")
        print(f"[Step 4 - Center+Translate] Final translation: ({tx:.3f}, {ty:.3f}, {tz:.3f})")
        print(f"[Step 4 - Center+Translate] BB: xlen={bb4.xlen:.3f} ylen={bb4.ylen:.3f} zlen={bb4.zlen:.3f}")
        print(f"[Step 4 - Center+Translate] BB-Center: ({cen4.x:.3f}, {cen4.y:.3f}, {cen4.z:.3f}) expected=({tx:.3f}, {ty:.3f}, {tz:.3f})")
        ok4 = (abs(cen4.x - tx) < 1e-6) and (abs(cen4.y - ty) < 1e-6) and (abs(cen4.z - tz) < 1e-6)
        print(f"[Step 4 - Center+Translate] {'PASS' if ok4 else 'MISMATCH: not centered/translated as expected'}")
    
        # --- Final object verification ---
        TOL = 1e-6
    
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
        c = final.Center()
    
        # After rotation about X by +90°: original Y extent (trap_h) becomes Z extent, original Z extent (length) becomes Y extent.
        assert abs(bb.xlen - top_w) < TOL, f"X size: expected {top_w} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - length) < TOL, f"Y size (thickness after rotation): expected {length} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - trap_h) < TOL, f"Z size (height after rotation): expected {trap_h} mm, got {bb.zlen} mm"
    
        expected_vol = ((base_w + top_w) / 2.0 * trap_h) * length
        assert abs(vol - expected_vol) / expected_vol < 1e-9, f"Volume: expected {expected_vol}, got {vol}"
    
        # A trapezoid prism should have 6 planar faces.
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Centering/placement check (bounding-box center)
        assert abs(c.x - tx) < TOL and abs(c.y - ty) < TOL and abs(c.z - tz) < TOL, \
            f"BB-Center: expected ({tx},{ty},{tz}), got ({c.x},{c.y},{c.z})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520570/gpt_generated.stl')
