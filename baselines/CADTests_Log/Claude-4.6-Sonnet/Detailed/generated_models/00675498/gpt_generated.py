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
        rect_x = 0.75          # rectangle length in X
        rect_y = 0.664347      # rectangle width in Y
        trap_height = 0.374227 # trapezoid height (extends in X)
        trap_long_base = 0.562673   # longer base of trapezoid (in Y)
        trap_short_base = 0.280836  # shorter base of trapezoid (in Y)
        extrude_depth = 0.664347    # extrusion depth in Z
    
        # --- Step 1: Build the 2D profile as a closed polygon ---
        # Profile vertices (in XY plane):
        # Rectangle occupies x=[0, rect_x], y=[0, rect_y]
        # Trapezoid attached at x=rect_x, longer base from y=0 to y=trap_long_base
        # Trapezoid extends to x=rect_x+trap_height, shorter base from y=0 to y=trap_short_base
        # Right trapezoid: bottom edge is horizontal (right angle at bottom-right)
    
        # Vertices going counter-clockwise:
        # 0: (0, 0)
        # 1: (rect_x + trap_height, 0)          -- bottom-right of trapezoid
        # 2: (rect_x + trap_height, trap_short_base)  -- top-right of trapezoid
        # 3: (rect_x, trap_long_base)            -- top of longer base
        # 4: (rect_x, rect_y)                   -- top-right of rectangle
        # 5: (0, rect_y)                         -- top-left of rectangle
    
        total_x = rect_x + trap_height  # 0.75 + 0.374227 = 1.124227
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(total_x, 0)
            .lineTo(total_x, trap_short_base)
            .lineTo(rect_x, trap_long_base)
            .lineTo(rect_x, rect_y)
            .lineTo(0, rect_y)
            .close()
            .extrude(extrude_depth)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Profile+Extrude] BoundingBox:")
        print(f"  xlen={bb.xlen:.6f} (expected {total_x:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected {rect_y:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected {extrude_depth:.6f})")
        print(f"  xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"  ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}")
        print(f"  zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
        # Volume: area of profile * depth
        # Profile area = rectangle area + trapezoid area
        rect_area = rect_x * rect_y
        trap_area = 0.5 * (trap_long_base + trap_short_base) * trap_height
        profile_area = rect_area + trap_area
        expected_vol = profile_area * extrude_depth
        actual_vol = result.val().Volume()
        print(f"[Step 1 - Profile+Extrude] Volume: {actual_vol:.6f} (expected {expected_vol:.6f})")
        print(f"  rect_area={rect_area:.6f}, trap_area={trap_area:.6f}, profile_area={profile_area:.6f}")
    
        face_count = result.faces().size()
        print(f"[Step 1 - Profile+Extrude] Face count: {face_count} (expected 7 for this profile)")
    
        x_ok = abs(bb.xlen - total_x) < 0.001
        y_ok = abs(bb.ylen - rect_y) < 0.001
        z_ok = abs(bb.zlen - extrude_depth) < 0.001
        vol_ok = abs(actual_vol - expected_vol) / expected_vol < 0.01
        print(f"[Step 1] {'PASS' if x_ok and y_ok and z_ok and vol_ok else 'MISMATCH'}: x={x_ok}, y={y_ok}, z={z_ok}, vol={vol_ok}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - total_x) < TOL, \
            f"X extent: expected {total_x:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - rect_y) < TOL, \
            f"Y extent: expected {rect_y:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth:.6f}, got {bb.zlen:.6f}"
    
        # Origin alignment
        assert abs(bb.xmin) < TOL, f"xmin should be ~0, got {bb.xmin:.6f}"
        assert abs(bb.ymin) < TOL, f"ymin should be ~0, got {bb.ymin:.6f}"
        assert abs(bb.zmin) < TOL, f"zmin should be ~0, got {bb.zmin:.6f}"
    
        # Volume check
        rect_area = rect_x * rect_y
        trap_area = 0.5 * (trap_long_base + trap_short_base) * trap_height
        profile_area = rect_area + trap_area
        expected_vol = profile_area * extrude_depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: the profile has 6 edges → 6 side faces + 2 end faces (top/bottom) = 8 faces
        # But the profile has 6 vertices → 6 edges → 6 lateral faces + 2 profile faces = 8
        face_count = result.faces().size()
        assert face_count == 8, \
            f"Face count: expected 8, got {face_count}"
    
        # Check that the solid contains a point inside the rectangle region
        solid = result.val()
        assert solid.isInside((0.3, 0.3, 0.3)), \
            "Point (0.3, 0.3, 0.3) should be inside the rectangle region"
    
        # Check that the solid contains a point inside the trapezoid region
        assert solid.isInside((0.9, 0.1, 0.3)), \
            "Point (0.9, 0.1, 0.3) should be inside the trapezoid region"
    
        # Check that a point above the trapezoid's shorter base is outside
        assert not solid.isInside((total_x - 0.01, trap_short_base + 0.05, 0.3)), \
            "Point above trapezoid shorter base should be outside"
    
        # Check that a point in the 'notch' area (above trap_long_base, right of rect_x) is outside
        assert not solid.isInside((rect_x + 0.1, rect_y - 0.01, 0.3)), \
            "Point in notch area should be outside"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00675498/gpt_generated.stl')
