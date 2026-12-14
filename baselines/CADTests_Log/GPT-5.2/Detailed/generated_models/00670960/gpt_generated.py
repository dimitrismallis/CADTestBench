import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 0.75
        W = 0.605769
        t = 0.018035
    
        base_len = 0.375
        side_len = 0.028846
        base_angle_deg = 45.0
    
        a = math.radians(base_angle_deg)
        trap_h = side_len * math.sin(a)
        x_inset = side_len * math.cos(a)
        top_len = base_len - 2.0 * x_inset
    
        x_offset = 0.03  # slight right shift
    
        print("[Step 0 - Params]"
              f" Rect L={L}, W={W}, thickness t={t}")
        print("[Step 0 - Params]"
              f" Trapezoid base={base_len}, side={side_len}, angle={base_angle_deg}deg"
              f" => height={trap_h:.6f}, top={top_len:.6f}, inset={x_inset:.6f}, x_offset={x_offset:.6f}")
        print("[Step 0 - Params]"
              f" {'PASS' if top_len > 0 else 'MISMATCH: top base computed <= 0 (invalid trapezoid)'}")
    
        # --- Step 1: Build closed wire profile on XY (rectangle with trapezoid bump on +Y edge) ---
        y_base = W / 2.0
    
        xL = x_offset - base_len / 2.0
        xR = x_offset + base_len / 2.0
        yT = y_base + trap_h
        xTL = xL + x_inset
        xTR = xR - x_inset
    
        profile_wire_wp = (
            cq.Workplane("XY")
            .moveTo(-L/2.0, -W/2.0)          # bottom-left
            .lineTo(L/2.0, -W/2.0)           # bottom-right
            .lineTo(L/2.0, y_base)           # top-right corner
            .lineTo(xR, y_base)              # along top edge to trapezoid base right
            .lineTo(xTR, yT)                 # up-left
            .lineTo(xTL, yT)                 # top base
            .lineTo(xL, y_base)              # down-left
            .lineTo(-L/2.0, y_base)          # to top-left corner
            .close()
        )
    
        # Convert selected wire -> pending wire so extrude can consume it reliably
        profile_pending = profile_wire_wp.wire().toPending()
    
        # --- Debug: Step 1 ---
        tiny = profile_pending.extrude(0.001)
        bb1 = tiny.val().BoundingBox()
        print(f"[Step 1 - Profile (tiny extrude)] BB x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Profile] Expected x~{L:.6f}, y~{(W+trap_h):.6f}, z~0.001000")
        print(f"[Step 1 - Profile] Faces: total={tiny.faces().size()}, planar={tiny.faces('%Plane').size()}, cylindrical={tiny.faces('%Cylinder').size()}")
        x_ok = abs(bb1.xlen - L) < 5e-3
        y_ok = abs(bb1.ylen - (W + trap_h)) < 5e-3
        z_ok = abs(bb1.zlen - 0.001) < 5e-4
        print(f"[Step 1 - Profile] {'PASS' if (x_ok and y_ok and z_ok) else 'MISMATCH: extents off (x_ok=%s, y_ok=%s, z_ok=%s)' % (x_ok, y_ok, z_ok)}")
    
        # --- Step 2: Extrude to final thickness ---
        # Recreate pending wire (since extrude consumes pending wires)
        profile_pending2 = profile_wire_wp.wire().toPending()
        result = profile_pending2.extrude(t)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        print(f"[Step 2 - Extrude] BB x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected z={t:.6f}, x~{L:.6f}, y~{(W+trap_h):.6f}")
        print(f"[Step 2 - Extrude] Volume={vol2:.9f}")
        print(f"[Step 2 - Extrude] Faces: total={result.faces().size()}, planar={result.faces('%Plane').size()}, cylindrical={result.faces('%Cylinder').size()}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb2.zlen - t) < 5e-4 else 'MISMATCH: thickness wrong'}")
    
        # --- Final object verification ---
        TOL = 2e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_x = L
        exp_y = W + trap_h
        exp_z = t
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X expected ~{exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y expected ~{exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < 5e-4, f"Thickness (Z) expected {exp_z}, got {bb.zlen}"
    
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        rect_area = L * W
        trap_area = (base_len + top_len) * 0.5 * trap_h
        exp_vol = (rect_area + trap_area) * t
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - exp_vol) / exp_vol if exp_vol else 0.0
        assert rel_err < 0.08, f"Volume expected ~{exp_vol}, got {actual_vol} (rel err {rel_err:.3f})"
    
        assert abs(bb.ymax - (W/2.0 + trap_h)) < TOL, f"ymax expected ~{(W/2.0 + trap_h)}, got {bb.ymax}"
        assert abs(bb.ymin - (-W/2.0)) < TOL, f"ymin expected ~{-W/2.0}, got {bb.ymin}"
    
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0, f"Expected COM x > 0 due to right-shifted trapezoid, got {com.x}"
        assert com.x < 0.1, f"Expected only slight right shift (x < 0.1), got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670960/gpt_generated.stl')
