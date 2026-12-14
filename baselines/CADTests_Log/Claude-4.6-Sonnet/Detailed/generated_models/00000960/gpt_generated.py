import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_l = 0.75       # length (X)
        base_w = 0.75       # width (Y)
        base_h = 0.00195    # height (Z)
    
        tab_l = 0.281257    # length (X)
        tab_w = 0.0625      # width (Y)
        tab_h = 0.00195     # height (Z) — same as base, connects at same Z level
    
        # --- Step 1: Create base rectangle (plate) centered at origin ---
        base = cq.Workplane("XY").box(base_l, base_w, base_h)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = base_l * base_w * base_h
        print(f"[Step 1 - Base plate] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base plate] Expected:    x={base_l:.6f}, y={base_w:.6f}, z={base_h:.6f}")
        print(f"[Step 1 - Base plate] Volume: {vol1:.8f} (expected: {expected_vol1:.8f})")
        print(f"[Step 1 - Base plate] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base plate] X range: [{bb1.xmin:.6f}, {bb1.xmax:.6f}]")
        print(f"[Step 1 - Base plate] Y range: [{bb1.ymin:.6f}, {bb1.ymax:.6f}]")
        print(f"[Step 1 - Base plate] Z range: [{bb1.zmin:.6f}, {bb1.zmax:.6f}]")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb1.xlen - base_l) < 1e-5 and abs(bb1.ylen - base_w) < 1e-5 and abs(bb1.zlen - base_h) < 1e-5 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create tab rectangle ---
        # Tab connects to the right edge of base plate (X = base_l/2 = 0.375)
        # Tab starts at X = 0.375, extends right by tab_l
        # Tab center X = base_l/2 + tab_l/2
        # Tab center Y = 0 (centered in Y, same as base)
        # Tab center Z = 0 (starts "halfway up" base height, i.e., same Z center)
        tab_cx = base_l / 2.0 + tab_l / 2.0
        tab_cy = 0.0
        tab_cz = 0.0
    
        print(f"\n[Step 2 - Tab] Computed center: ({tab_cx:.6f}, {tab_cy:.6f}, {tab_cz:.6f})")
        print(f"[Step 2 - Tab] Tab left edge at X = {base_l/2:.6f} (right edge of base plate)")
        print(f"[Step 2 - Tab] Tab right edge at X = {base_l/2 + tab_l:.6f}")
    
        tab = cq.Workplane("XY").box(tab_l, tab_w, tab_h, centered=True).translate((tab_cx, tab_cy, tab_cz))
    
        # --- Debug: Step 2 ---
        bb2 = tab.val().BoundingBox()
        vol2 = tab.val().Volume()
        expected_vol2 = tab_l * tab_w * tab_h
        print(f"[Step 2 - Tab] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Tab] Expected:    x={tab_l:.6f}, y={tab_w:.6f}, z={tab_h:.6f}")
        print(f"[Step 2 - Tab] Volume: {vol2:.8f} (expected: {expected_vol2:.8f})")
        print(f"[Step 2 - Tab] X range: [{bb2.xmin:.6f}, {bb2.xmax:.6f}]")
        print(f"[Step 2 - Tab] Y range: [{bb2.ymin:.6f}, {bb2.ymax:.6f}]")
        print(f"[Step 2 - Tab] Z range: [{bb2.zmin:.6f}, {bb2.zmax:.6f}]")
        print(f"[Step 2 - Tab] Left edge at X={bb2.xmin:.6f} (expected: {base_l/2:.6f})")
        print(f"[Step 2 - Tab] {'PASS' if abs(bb2.xmin - base_l/2) < 1e-5 and abs(bb2.xlen - tab_l) < 1e-5 else 'MISMATCH: tab position or size wrong'}")
    
        # --- Step 3: Union base plate and tab ---
        result = base.union(tab)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # Expected volume: base + tab (they share an edge, not overlapping volume)
        expected_vol3 = expected_vol1 + expected_vol2
        expected_xlen = base_l + tab_l   # total X span
        expected_ylen = base_w           # Y span is base plate width (larger)
        expected_zlen = base_h           # Z span same for both
    
        print(f"\n[Step 3 - Union] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Union] Expected:    x={expected_xlen:.6f}, y={expected_ylen:.6f}, z={expected_zlen:.6f}")
        print(f"[Step 3 - Union] Volume: {vol3:.8f} (expected: {expected_vol3:.8f})")
        print(f"[Step 3 - Union] X range: [{bb3.xmin:.6f}, {bb3.xmax:.6f}]")
        print(f"[Step 3 - Union] Y range: [{bb3.ymin:.6f}, {bb3.ymax:.6f}]")
        print(f"[Step 3 - Union] Z range: [{bb3.zmin:.6f}, {bb3.zmax:.6f}]")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] X PASS: {abs(bb3.xlen - expected_xlen) < 1e-5}")
        print(f"[Step 3 - Union] Y PASS: {abs(bb3.ylen - expected_ylen) < 1e-5}")
        print(f"[Step 3 - Union] Z PASS: {abs(bb3.zlen - expected_zlen) < 1e-5}")
        print(f"[Step 3 - Union] Vol PASS: {abs(vol3 - expected_vol3) / expected_vol3 < 0.01}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.xlen - expected_xlen) < 1e-5 and abs(bb3.ylen - expected_ylen) < 1e-5 and abs(bb3.zlen - expected_zlen) < 1e-5 else 'MISMATCH: union bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb.xlen - (base_l + tab_l)) < TOL, \
            f"X length: expected {base_l + tab_l:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - base_w) < TOL, \
            f"Y length: expected {base_w:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - base_h) < TOL, \
            f"Z length: expected {base_h:.6f}, got {bb.zlen:.6f}"
    
        # X range: base plate left edge at -base_l/2, tab right edge at base_l/2 + tab_l
        assert abs(bb.xmin - (-base_l / 2)) < TOL, \
            f"X min: expected {-base_l/2:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.xmax - (base_l / 2 + tab_l)) < TOL, \
            f"X max: expected {base_l/2 + tab_l:.6f}, got {bb.xmax:.6f}"
    
        # Y range: centered at 0, base plate is wider
        assert abs(bb.ymin - (-base_w / 2)) < TOL, \
            f"Y min: expected {-base_w/2:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - (base_w / 2)) < TOL, \
            f"Y max: expected {base_w/2:.6f}, got {bb.ymax:.6f}"
    
        # Z range: centered at 0
        assert abs(bb.zmin - (-base_h / 2)) < TOL, \
            f"Z min: expected {-base_h/2:.6f}, got {bb.zmin:.6f}"
        assert abs(bb.zmax - (base_h / 2)) < TOL, \
            f"Z max: expected {base_h/2:.6f}, got {bb.zmax:.6f}"
    
        # Volume: base + tab (no overlap since they share only an edge)
        expected_vol_final = base_l * base_w * base_h + tab_l * tab_w * tab_h
        assert abs(vol - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.8f}, got {vol:.8f}"
    
        # Tab is inside the solid at a point in the tab region
        tab_test_point = (base_l / 2 + tab_l / 2, 0, 0)
        assert result.val().isInside(tab_test_point), \
            f"Tab region point {tab_test_point} should be inside the solid"
    
        # Base plate is inside the solid at its center
        base_test_point = (0, 0, 0)
        assert result.val().isInside(base_test_point), \
            f"Base plate center {base_test_point} should be inside the solid"
    
        # Point outside the solid (far right of tab)
        outside_point = (base_l / 2 + tab_l + 0.1, 0, 0)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the solid"
    
        # Point outside in Y (beyond base plate width)
        outside_y_point = (0, base_w / 2 + 0.1, 0)
        assert not result.val().isInside(outside_y_point), \
            f"Point {outside_y_point} should be outside the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00000960/gpt_generated.stl')
