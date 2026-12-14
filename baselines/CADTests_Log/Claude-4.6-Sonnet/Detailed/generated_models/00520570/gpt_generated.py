import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_width = 0.767871    # bottom width (narrower)
        top_width  = 1.04978     # top width (wider)
        height     = 0.576632    # height of trapezoid
        length     = 0.012814    # extrusion depth (thickness)
    
        # --- Step 1: Define trapezoid vertices (centered at origin in XY plane) ---
        # The trapezoid is isosceles, centered horizontally.
        # Bottom edge: from -base_width/2 to +base_width/2 at y = -height/2
        # Top edge:    from -top_width/2  to +top_width/2  at y = +height/2
        half_base = base_width / 2.0
        half_top  = top_width  / 2.0
        half_h    = height     / 2.0
    
        # Vertices in order (CCW when viewed from +Z):
        # Bottom-left, Bottom-right, Top-right, Top-left
        v_bl = (-half_base, -half_h)
        v_br = ( half_base, -half_h)
        v_tr = ( half_top,   half_h)
        v_tl = (-half_top,   half_h)
    
        print(f"[Step 1 - Vertices] Bottom-left:  {v_bl}")
        print(f"[Step 1 - Vertices] Bottom-right: {v_br}")
        print(f"[Step 1 - Vertices] Top-right:    {v_tr}")
        print(f"[Step 1 - Vertices] Top-left:     {v_tl}")
        print(f"[Step 1 - Vertices] Expected base_width={base_width}, top_width={top_width}, height={height}")
    
        # --- Step 2: Create the 2D trapezoidal wire and extrude ---
        result = (
            cq.Workplane("XY")
            .moveTo(v_bl[0], v_bl[1])
            .lineTo(v_br[0], v_br[1])
            .lineTo(v_tr[0], v_tr[1])
            .lineTo(v_tl[0], v_tl[1])
            .close()
            .extrude(length)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
    
        print(f"\n[Step 2 - Extrude] BoundingBox:")
        print(f"  xlen={bb.xlen:.6f} (expected top_width={top_width:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected height={height:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected length={length:.6f})")
        print(f"  xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"  ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}")
        print(f"  zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
        # Volume of trapezoid prism = 0.5*(base+top)*height * length
        expected_vol = 0.5 * (base_width + top_width) * height * length
        print(f"\n[Step 2 - Extrude] Volume: {vol:.8f}")
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.8f}")
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.01
        print(f"[Step 2 - Extrude] Volume PASS/MISMATCH: {'PASS' if vol_ok else 'MISMATCH'}")
    
        print(f"\n[Step 2 - Extrude] Face count: {face_count} (expected 6 for trapezoidal prism)")
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected 12 for trapezoidal prism)")
        print(f"[Step 2 - Extrude] Face PASS/MISMATCH: {'PASS' if face_count == 6 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Edge PASS/MISMATCH: {'PASS' if edge_count == 12 else 'MISMATCH'}")
    
        xlen_ok = abs(bb.xlen - top_width) < 1e-5
        ylen_ok = abs(bb.ylen - height) < 1e-5
        zlen_ok = abs(bb.zlen - length) < 1e-5
        print(f"\n[Step 2 - Extrude] xlen PASS/MISMATCH: {'PASS' if xlen_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen PASS/MISMATCH: {'PASS' if ylen_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen PASS/MISMATCH: {'PASS' if zlen_ok else 'MISMATCH'}")
    
        # --- Step 3: Verify X symmetry ---
        center = result.val().Center()
        print(f"\n[Step 3 - Centering] Center of mass: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})")
        print(f"[Step 3 - Centering] Expected centroid X: 0.000000 (symmetric about Y axis)")
        print(f"[Step 3 - Centering] Expected centroid Z: {length/2:.6f} (mid-thickness)")
        cx_ok = abs(center.x) < 1e-4
        cz_ok = abs(center.z - length / 2.0) < 1e-4
        print(f"[Step 3 - Centering] X center PASS/MISMATCH: {'PASS' if cx_ok else 'MISMATCH'}")
        print(f"[Step 3 - Centering] Z center PASS/MISMATCH: {'PASS' if cz_ok else 'MISMATCH'}")
    
        # Use centerOfMass for a more reliable centroid check
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 3 - Centering] centerOfMass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
        # The centroid Y should be between -half_h and +half_h
        # Since top is wider, centroid Y > 0 (pulled toward wider top)
        # Analytical: y_com = -half_h + h/3*(2*top + base)/(top+base)
        y_com_analytical = -half_h + height / 3.0 * (2.0 * top_width + base_width) / (top_width + base_width)
        print(f"[Step 3 - Centering] Analytical centroid Y: {y_com_analytical:.6f}")
        print(f"[Step 3 - Centering] centerOfMass Y in range (-half_h, +half_h): "
              f"{'PASS' if -half_h < com.y < half_h else 'MISMATCH'}")
    
        # --- Step 4: Verify bottom and top face widths ---
        bottom_face = result.faces("<Y").val()
        bb_bottom = bottom_face.BoundingBox()
        top_face = result.faces(">Y").val()
        bb_top = top_face.BoundingBox()
    
        print(f"\n[Step 4 - Face widths] Bottom face xlen: {bb_bottom.xlen:.6f} (expected {base_width:.6f})")
        print(f"[Step 4 - Face widths] Top face xlen:    {bb_top.xlen:.6f} (expected {top_width:.6f})")
        bottom_ok = abs(bb_bottom.xlen - base_width) < 1e-5
        top_ok    = abs(bb_top.xlen - top_width) < 1e-5
        print(f"[Step 4 - Face widths] Bottom face PASS/MISMATCH: {'PASS' if bottom_ok else 'MISMATCH'}")
        print(f"[Step 4 - Face widths] Top face PASS/MISMATCH: {'PASS' if top_ok else 'MISMATCH'}")
    
        # --- Step 5: Slant face areas ---
        slant_length = math.sqrt(((top_width - base_width) / 2.0) ** 2 + height ** 2)
        expected_slant_area = slant_length * length
        all_face_areas = sorted([f.Area() for f in result.faces().vals()])
        print(f"\n[Step 5 - Slant faces] Slant length: {slant_length:.6f}")
        print(f"[Step 5 - Slant faces] Expected slant face area: {expected_slant_area:.6f}")
        print(f"[Step 5 - Slant faces] All face areas (sorted): {[f'{a:.6f}' for a in all_face_areas]}")
        trap_area = 0.5 * (base_width + top_width) * height
        print(f"[Step 5 - Slant faces] Expected trapezoid face area: {trap_area:.6f}")
        slant_count = sum(1 for a in all_face_areas if abs(a - expected_slant_area) < 1e-4)
        print(f"[Step 5 - Slant faces] Slant face count: {slant_count} (expected 2)")
        print(f"[Step 5 - Slant faces] PASS/MISMATCH: {'PASS' if slant_count == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb.xlen - top_width) < TOL, \
            f"X extent (top_width): expected {top_width:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - height) < TOL, \
            f"Y extent (height): expected {height:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - length) < TOL, \
            f"Z extent (length): expected {length:.6f}, got {bb.zlen:.6f}"
    
        # Centering checks (X symmetric about 0)
        assert abs(bb.xmin + half_top) < TOL, \
            f"xmin: expected {-half_top:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.xmax - half_top) < TOL, \
            f"xmax: expected {half_top:.6f}, got {bb.xmax:.6f}"
        assert abs(bb.ymin + half_h) < TOL, \
            f"ymin: expected {-half_h:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - half_h) < TOL, \
            f"ymax: expected {half_h:.6f}, got {bb.ymax:.6f}"
    
        # Volume check
        expected_vol = 0.5 * (base_width + top_width) * height * length
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.8f}, got {vol:.8f}"
    
        # Face count: trapezoidal prism has 6 faces
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Edge count: trapezoidal prism has 12 edges
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # X symmetry: center of mass X should be 0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X (symmetry): expected 0.0, got {com.x:.6f}"
    
        # Z centroid at mid-thickness
        assert abs(com.z - length / 2.0) < TOL, \
            f"Center of mass Z (mid-thickness): expected {length/2.0:.6f}, got {com.z:.6f}"
    
        # Y centroid must be between ymin and ymax (inside the solid)
        assert bb.ymin < com.y < bb.ymax, \
            f"Center of mass Y must be inside [{bb.ymin:.6f}, {bb.ymax:.6f}], got {com.y:.6f}"
    
        # Since top is wider than base, centroid Y should be above geometric center (> 0)
        assert com.y > 0, \
            f"Center of mass Y should be positive (top is wider), got {com.y:.6f}"
    
        # Bottom face width = base_width (narrower)
        bottom_face = result.faces("<Y").val()
        bb_bottom = bottom_face.BoundingBox()
        assert abs(bb_bottom.xlen - base_width) < TOL, \
            f"Bottom face width: expected {base_width:.6f}, got {bb_bottom.xlen:.6f}"
    
        # Top face width = top_width (wider)
        top_face = result.faces(">Y").val()
        bb_top = top_face.BoundingBox()
        assert abs(bb_top.xlen - top_width) < TOL, \
            f"Top face width: expected {top_width:.6f}, got {bb_top.xlen:.6f}"
    
        # Isosceles: two slant faces have equal area
        slant_length = math.sqrt(((top_width - base_width) / 2.0) ** 2 + height ** 2)
        expected_slant_area = slant_length * length
        all_face_areas = sorted([f.Area() for f in result.faces().vals()])
        slant_count = sum(1 for a in all_face_areas if abs(a - expected_slant_area) < TOL * 10)
        assert slant_count == 2, \
            f"Isosceles slant faces: expected 2 faces with area ~{expected_slant_area:.6f}, found {slant_count}. Areas: {all_face_areas}"
    
        # Front and back trapezoid faces have equal area
        trap_area = 0.5 * (base_width + top_width) * height
        trap_count = sum(1 for a in all_face_areas if abs(a - trap_area) < TOL * 10)
        assert trap_count == 2, \
            f"Trapezoid faces: expected 2 faces with area ~{trap_area:.6f}, found {trap_count}. Areas: {all_face_areas}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520570/gpt_generated.stl')
