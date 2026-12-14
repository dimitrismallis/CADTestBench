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
        sq_len   = 1.1056      # square length (X direction)
        sq_wid   = 1.22951     # square width  (Y direction)
        rect_w   = 0.368852    # rectangle horizontal extent (protrudes left/right)
        rect_h   = 2 * rect_w  # rectangle vertical extent = 0.737704
    
        # Derived half-dimensions
        hx = sq_len / 2        # half of square in X
        hy = sq_wid / 2        # half of square in Y
        rh = rect_h / 2        # half of rect height in Y
    
        # --- Step 1: Build the closed 2D profile as a single wire ---
        # The profile is a cross/plus-like shape:
        # Central square + left tab + right tab
        # Trace the outline clockwise starting from top-left corner of central square
        #
        # Key X coordinates:
        #   left outer:  -(hx + rect_w)
        #   left inner:  -hx
        #   right inner: +hx
        #   right outer: +(hx + rect_w)
        #
        # Key Y coordinates:
        #   top of square:    +hy
        #   top of rect tab:  +rh
        #   bottom of rect:   -rh
        #   bottom of square: -hy
    
        lx_out = -(hx + rect_w)
        lx_in  = -hx
        rx_in  =  hx
        rx_out =  hx + rect_w
    
        y_top  =  hy
        y_rh   =  rh
        y_rh_n = -rh
        y_bot  = -hy
    
        # Trace the outline (counter-clockwise when viewed from +Z):
        # Start at top-left of central square, go right along top, then down right side
        # with right tab, then left along bottom, then up left side with left tab.
        profile = (
            cq.Workplane("XY")
            .moveTo(lx_in, y_top)       # top-left of central square
            .lineTo(rx_in, y_top)       # top edge of square → top-right
            .lineTo(rx_in, y_rh)        # down right side to top of right tab
            .lineTo(rx_out, y_rh)       # right into right tab (top edge)
            .lineTo(rx_out, y_rh_n)     # down right tab
            .lineTo(rx_in, y_rh_n)      # back left to right inner edge
            .lineTo(rx_in, y_bot)       # down to bottom-right of square
            .lineTo(lx_in, y_bot)       # left along bottom edge
            .lineTo(lx_in, y_rh_n)     # up to bottom of left tab
            .lineTo(lx_out, y_rh_n)    # left into left tab (bottom edge)
            .lineTo(lx_out, y_rh)      # up left tab
            .lineTo(lx_in, y_rh)       # back right to left inner edge
            .close()                    # close back to start (lx_in, y_top)
        )
    
        # --- Debug: Step 1 ---
        bb1 = profile.val().BoundingBox()
        print(f"[Step 1 - Profile wire] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}")
        expected_xlen = sq_len + 2 * rect_w
        expected_ylen = sq_wid
        print(f"[Step 1 - Profile wire] Expected xlen={expected_xlen:.5f}, ylen={expected_ylen:.5f}")
        print(f"[Step 1 - Profile wire] {'PASS' if abs(bb1.xlen - expected_xlen) < 0.001 and abs(bb1.ylen - expected_ylen) < 0.001 else 'MISMATCH: profile dimensions wrong'}")
    
        # --- Step 2: Extrude the profile ---
        depth = 0.122951
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Extruded] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Extruded] Expected: x={expected_xlen:.5f}, y={expected_ylen:.5f}, z={depth:.5f}")
    
        # Volume calculation:
        # Central square area + 2 * rect area
        sq_area   = sq_len * sq_wid
        rect_area = rect_w * rect_h
        total_area = sq_area + 2 * rect_area
        expected_vol = total_area * depth
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extruded] Volume: {actual_vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Extruded] Volume diff: {abs(actual_vol - expected_vol):.6f}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extruded] Face count: {face_count}")
        # The profile has 12 edges → 12 side faces + 1 top + 1 bottom = 14 faces
        print(f"[Step 2 - Extruded] Expected face count: 14 (12 sides + top + bottom)")
        print(f"[Step 2 - Extruded] {'PASS' if abs(bb2.zlen - depth) < 0.001 else 'MISMATCH: depth wrong'}")
        print(f"[Step 2 - Extruded] Volume {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X extent: expected {expected_xlen:.5f}, got {bb.xlen:.5f}"
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y extent: expected {expected_ylen:.5f}, got {bb.ylen:.5f}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z extent (depth): expected {depth:.5f}, got {bb.zlen:.5f}"
    
        # Volume check
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 12 side faces + 1 top + 1 bottom = 14
        assert face_count == 14, \
            f"Face count: expected 14, got {face_count}"
    
        # Top and bottom planar faces
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top face count: expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom face count: expected 1, got {bot_faces}"
    
        # Check the object is centered at X=0, Y=0
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.5f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.5f}"
    
        # Check that the left and right tabs exist by probing points inside them
        # Left tab center: x = -(hx + rect_w/2), y = 0, z = depth/2
        left_tab_pt  = (-(hx + rect_w / 2), 0, depth / 2)
        right_tab_pt = ( (hx + rect_w / 2), 0, depth / 2)
        solid = result.val()
        assert solid.isInside(left_tab_pt),  f"Left tab point {left_tab_pt} not inside solid"
        assert solid.isInside(right_tab_pt), f"Right tab point {right_tab_pt} not inside solid"
    
        # Check corners of square that should be inside
        sq_center_pt = (0, 0, depth / 2)
        assert solid.isInside(sq_center_pt), f"Square center {sq_center_pt} not inside solid"
    
        # Check that corners outside the profile are NOT inside
        # Top-left outer corner (above left tab)
        outside_pt = (-(hx + rect_w / 2), hy, depth / 2)
        assert not solid.isInside(outside_pt), \
            f"Point {outside_pt} should be outside solid but is inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997065/gpt_generated.stl')
