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
        rect_length = 160.0   # long dimension (X)
        rect_width  = 20.0    # short dimension (Y)
        rect_height = 4.0     # small extrusion (Z)
    
        sq_side_x   = rect_length / 16   # 10.0  (length of square along X)
        sq_side_y   = rect_width         # 20.0  (same width as rectangle)
        sq_height   = rect_height / 3.0  # ~1.333 (1/3 of extrusion)
    
        # --- Step 1: Base rectangle extruded ---
        # Centered at origin: X in [-80, 80], Y in [-10, 10], Z in [0, 4]
        base = (
            cq.Workplane("XY")
            .box(rect_length, rect_width, rect_height,
                 centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        print(f"[Step 1 - Base rect] BBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Base rect] Expected: {rect_length} x {rect_width} x {rect_height}")
        print(f"[Step 1 - Base rect] Volume: {vol:.3f}, Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Base rect] Faces: {base.faces().size()} (expected 6)")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb.xlen - rect_length) < 0.01 and abs(bb.ylen - rect_width) < 0.01 and abs(bb.zlen - rect_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Build the two small squares (tabs) ---
        # Each tab: sq_side_x=10 wide (X), sq_side_y=20 wide (Y), sq_height=1.333 tall (Z)
        # Tab on +X end: centered at X = 80 + 10/2 = 85, Y=0, Z in [0, sq_height]
        # Tab on -X end: centered at X = -80 - 10/2 = -85, Y=0, Z in [0, sq_height]
    
        tab_x_offset = rect_length / 2 + sq_side_x / 2  # 80 + 5 = 85
    
        tab_pos = (
            cq.Workplane("XY")
            .box(sq_side_x, sq_side_y, sq_height,
                 centered=(True, True, False))
            .translate((tab_x_offset, 0, 0))
        )
    
        tab_neg = (
            cq.Workplane("XY")
            .box(sq_side_x, sq_side_y, sq_height,
                 centered=(True, True, False))
            .translate((-tab_x_offset, 0, 0))
        )
    
        # --- Debug: Step 2 ---
        bb_tp = tab_pos.val().BoundingBox()
        bb_tn = tab_neg.val().BoundingBox()
        print(f"[Step 2 - Tab +X] BBox: x=[{bb_tp.xmin:.2f},{bb_tp.xmax:.2f}], y=[{bb_tp.ymin:.2f},{bb_tp.ymax:.2f}], z=[{bb_tp.zmin:.2f},{bb_tp.zmax:.2f}]")
        print(f"[Step 2 - Tab -X] BBox: x=[{bb_tn.xmin:.2f},{bb_tn.xmax:.2f}], y=[{bb_tn.ymin:.2f},{bb_tn.ymax:.2f}], z=[{bb_tn.zmin:.2f},{bb_tn.zmax:.2f}]")
        print(f"[Step 2 - Tab +X] xlen={bb_tp.xlen:.3f} (exp {sq_side_x:.3f}), ylen={bb_tp.ylen:.3f} (exp {sq_side_y:.3f}), zlen={bb_tp.zlen:.3f} (exp {sq_height:.3f})")
        print(f"[Step 2 - Tab +X] {'PASS' if abs(bb_tp.xlen - sq_side_x) < 0.01 and abs(bb_tp.ylen - sq_side_y) < 0.01 and abs(bb_tp.zlen - sq_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Tab -X] {'PASS' if abs(bb_tn.xlen - sq_side_x) < 0.01 and abs(bb_tn.ylen - sq_side_y) < 0.01 and abs(bb_tn.zlen - sq_height) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Union base + two tabs ---
        result = base.union(tab_pos).union(tab_neg)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        tab_vol = sq_side_x * sq_side_y * sq_height
        expected_total_vol = rect_length * rect_width * rect_height + 2 * tab_vol
        total_xlen = rect_length + 2 * sq_side_x  # 160 + 20 = 180
        print(f"[Step 3 - Union] BBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 3 - Union] Expected xlen={total_xlen:.3f}, ylen={rect_width:.3f}, zlen={rect_height:.3f}")
        print(f"[Step 3 - Union] Volume: {vol:.3f}, Expected: {expected_total_vol:.3f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] xlen {'PASS' if abs(bb.xlen - total_xlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Union] ylen {'PASS' if abs(bb.ylen - rect_width) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Union] zlen {'PASS' if abs(bb.zlen - rect_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Union] Volume {'PASS' if abs(vol - expected_total_vol) / expected_total_vol < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        expected_xlen = rect_length + 2 * sq_side_x   # 180
        expected_ylen = rect_width                      # 20
        expected_zlen = rect_height                     # 4
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X length: expected {expected_xlen}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y length: expected {expected_ylen}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - expected_zlen) < TOL, \
            f"Z length: expected {expected_zlen}, got {bb.zlen:.4f}"
    
        # Volume check
        vol = result.val().Volume()
        tab_vol = sq_side_x * sq_side_y * sq_height
        expected_vol = rect_length * rect_width * rect_height + 2 * tab_vol
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.3f}, got {vol:.3f}"
    
        # Symmetry: center of mass should be at X=0, Y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y:.4f}"
    
        # Tabs are at lower Z than base (sq_height < rect_height)
        assert sq_height < rect_height, \
            f"Tab height {sq_height:.4f} should be less than base height {rect_height:.4f}"
    
        # Tab dimensions
        assert abs(sq_side_x - rect_length / 16) < TOL, \
            f"Tab X side: expected {rect_length/16}, got {sq_side_x:.4f}"
        assert abs(sq_side_y - rect_width) < TOL, \
            f"Tab Y side: expected {rect_width}, got {sq_side_y:.4f}"
        assert abs(sq_height - rect_height / 3) < TOL, \
            f"Tab height: expected {rect_height/3:.4f}, got {sq_height:.4f}"
    
        # Bounding box extents: tabs extend symmetrically
        assert abs(bb.xmax - (rect_length / 2 + sq_side_x)) < TOL, \
            f"xmax: expected {rect_length/2 + sq_side_x}, got {bb.xmax:.4f}"
        assert abs(bb.xmin + (rect_length / 2 + sq_side_x)) < TOL, \
            f"xmin: expected {-(rect_length/2 + sq_side_x)}, got {bb.xmin:.4f}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672272/gpt_generated.stl')
