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
        sq_size   = 50.0   # main square side length
        sq_height = 20.0   # extrusion height of main square
        tab_width = sq_size / 5.0   # 10.0 — 1/5th of square width
        tab_len   = sq_size         # same length as square
        tab_height = sq_height      # same extrusion magnitude
    
        # --- Step 1: Main square block (50×50×20), extruded +Z, bottom at Z=0 ---
        main_block = (
            cq.Workplane("XY")
            .rect(sq_size, sq_size)
            .extrude(sq_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = main_block.val().BoundingBox()
        vol1 = main_block.val().Volume()
        expected_vol1 = sq_size * sq_size * sq_height
        print(f"[Step 1 - Main block] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Main block] Expected: {sq_size} x {sq_size} x {sq_height}")
        print(f"[Step 1 - Main block] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Main block] Faces: {main_block.faces().size()} (expected: 6)")
        print(f"[Step 1 - Main block] {'PASS' if abs(bb1.xlen - sq_size) < 0.01 and abs(bb1.ylen - sq_size) < 0.01 and abs(bb1.zlen - sq_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Left tab (10×50×20), attached to left side, extruded -Z ---
        # Main block is centered in XY: X from -25 to +25, Y from -25 to +25, Z from 0 to 20
        # Left tab: X from -25-10 to -25, Y from -25 to +25, Z from 0 to -20
        # We place the workplane on the bottom face (Z=0) and draw the left rectangle,
        # then extrude downward (combine with union).
    
        left_tab = (
            cq.Workplane("XY")
            .center(-sq_size/2 - tab_width/2, 0)   # center of left tab in XY
            .rect(tab_width, tab_len)
            .extrude(-tab_height)                   # extrude in -Z direction
        )
    
        # --- Debug: Step 2 ---
        bb2 = left_tab.val().BoundingBox()
        vol2 = left_tab.val().Volume()
        expected_vol2 = tab_width * tab_len * tab_height
        print(f"[Step 2 - Left tab] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Left tab] Expected: {tab_width} x {tab_len} x {tab_height}")
        print(f"[Step 2 - Left tab] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Left tab] Z range: zmin={bb2.zmin:.2f} (expected: {-tab_height:.2f}), zmax={bb2.zmax:.2f} (expected: 0.00)")
        print(f"[Step 2 - Left tab] X range: xmin={bb2.xmin:.2f} (expected: {-sq_size/2 - tab_width:.2f}), xmax={bb2.xmax:.2f} (expected: {-sq_size/2:.2f})")
        print(f"[Step 2 - Left tab] {'PASS' if abs(bb2.xlen - tab_width) < 0.01 and abs(bb2.ylen - tab_len) < 0.01 and abs(bb2.zlen - tab_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Right tab (10×50×20), attached to right side, extruded -Z ---
        right_tab = (
            cq.Workplane("XY")
            .center(sq_size/2 + tab_width/2, 0)    # center of right tab in XY
            .rect(tab_width, tab_len)
            .extrude(-tab_height)                   # extrude in -Z direction
        )
    
        # --- Debug: Step 3 ---
        bb3 = right_tab.val().BoundingBox()
        vol3 = right_tab.val().Volume()
        expected_vol3 = tab_width * tab_len * tab_height
        print(f"[Step 3 - Right tab] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Right tab] Expected: {tab_width} x {tab_len} x {tab_height}")
        print(f"[Step 3 - Right tab] Volume: {vol3:.2f} (expected: {expected_vol3:.2f})")
        print(f"[Step 3 - Right tab] Z range: zmin={bb3.zmin:.2f} (expected: {-tab_height:.2f}), zmax={bb3.zmax:.2f} (expected: 0.00)")
        print(f"[Step 3 - Right tab] X range: xmin={bb3.xmin:.2f} (expected: {sq_size/2:.2f}), xmax={bb3.xmax:.2f} (expected: {sq_size/2 + tab_width:.2f})")
        print(f"[Step 3 - Right tab] {'PASS' if abs(bb3.xlen - tab_width) < 0.01 and abs(bb3.ylen - tab_len) < 0.01 and abs(bb3.zlen - tab_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 4: Union all three parts ---
        result = main_block.union(left_tab).union(right_tab)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_vol4 = expected_vol1 + expected_vol2 + expected_vol3
        total_xlen = sq_size + 2 * tab_width   # 50 + 10 + 10 = 70
        print(f"[Step 4 - Union] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union] Expected overall: x={total_xlen:.2f}, y={sq_size:.2f}, z={sq_height + tab_height:.2f}")
        print(f"[Step 4 - Union] Volume: {vol4:.2f} (expected: {expected_vol4:.2f})")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Z range: zmin={bb4.zmin:.2f} (expected: {-tab_height:.2f}), zmax={bb4.zmax:.2f} (expected: {sq_height:.2f})")
        print(f"[Step 4 - Union] X range: xmin={bb4.xmin:.2f} (expected: {-sq_size/2 - tab_width:.2f}), xmax={bb4.xmax:.2f} (expected: {sq_size/2 + tab_width:.2f})")
        print(f"[Step 4 - Union] {'PASS' if abs(bb4.xlen - total_xlen) < 0.01 and abs(bb4.ylen - sq_size) < 0.01 else 'MISMATCH: overall dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        expected_xlen = sq_size + 2 * tab_width   # 70
        expected_ylen = sq_size                    # 50
        expected_zlen = sq_height + tab_height     # 40 (main goes +20, tabs go -20)
    
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"Overall X: expected {expected_xlen}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Overall Y: expected {expected_ylen}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - expected_zlen) < TOL, \
            f"Overall Z: expected {expected_zlen}, got {bb.zlen:.4f}"
    
        # Z extents
        assert abs(bb.zmin - (-tab_height)) < TOL, \
            f"Z min: expected {-tab_height}, got {bb.zmin:.4f}"
        assert abs(bb.zmax - sq_height) < TOL, \
            f"Z max: expected {sq_height}, got {bb.zmax:.4f}"
    
        # X extents (symmetric)
        assert abs(bb.xmin - (-sq_size/2 - tab_width)) < TOL, \
            f"X min: expected {-sq_size/2 - tab_width}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - (sq_size/2 + tab_width)) < TOL, \
            f"X max: expected {sq_size/2 + tab_width}, got {bb.xmax:.4f}"
    
        # Volume: three non-overlapping boxes
        expected_vol = sq_size**2 * sq_height + 2 * (tab_width * tab_len * tab_height)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # The main block top face should be at Z = sq_height
        top_faces = result.faces(">Z")
        top_bb = top_faces.val().BoundingBox()
        assert abs(top_bb.zmax - sq_height) < TOL, \
            f"Top face Z: expected {sq_height}, got {top_bb.zmax:.4f}"
    
        # The tab bottom faces should be at Z = -tab_height
        bot_faces = result.faces("<Z")
        bot_bb = bot_faces.val().BoundingBox()
        assert abs(bot_bb.zmin - (-tab_height)) < TOL, \
            f"Bottom face Z: expected {-tab_height}, got {bot_bb.zmin:.4f}"
    
        # Symmetry: center of mass should be at X=0, Y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.4f}"
    
        # The groove: a point inside the groove (between tabs, below Z=0) should NOT be inside the solid
        # e.g., point at (0, 0, -10) is inside the main block's Z range below 0 — but main block only goes down to Z=0
        # So (0, 0, -10) should be OUTSIDE the solid (it's in the groove between the two tabs)
        groove_point = cq.Vector(0, 0, -10)
        assert not result.val().isInside(groove_point), \
            f"Groove point {groove_point} should be OUTSIDE the solid (it's in the groove)"
    
        # A point inside the left tab should be inside the solid
        left_tab_point = cq.Vector(-sq_size/2 - tab_width/2, 0, -tab_height/2)
        assert result.val().isInside(left_tab_point), \
            f"Left tab point {left_tab_point} should be INSIDE the solid"
    
        # A point inside the right tab should be inside the solid
        right_tab_point = cq.Vector(sq_size/2 + tab_width/2, 0, -tab_height/2)
        assert result.val().isInside(right_tab_point), \
            f"Right tab point {right_tab_point} should be INSIDE the solid"
    
        # A point inside the main block should be inside the solid
        main_point = cq.Vector(0, 0, sq_height/2)
        assert result.val().isInside(main_point), \
            f"Main block point {main_point} should be INSIDE the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520130/gpt_generated.stl')
