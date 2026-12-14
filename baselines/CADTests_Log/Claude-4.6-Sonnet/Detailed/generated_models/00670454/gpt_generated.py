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
        length = 1.125      # X dimension
        width  = 1.5        # Y dimension
        height = 0.039474   # Z dimension
        hole_diameter = 0.059211
        hole_radius   = hole_diameter / 2.0
        inset_length  = 0.108553   # inset from left edge in X
        inset_width   = 0.098684   # inset from top/bottom edges in Y
    
        # Derived positions (box centered at origin)
        x_left   = -length / 2.0                    # left edge X = -0.5625
        hole_x   = x_left + inset_length            # = -0.5625 + 0.108553 = -0.453947
        hole_y_top    = +width / 2.0 - inset_width  # = +0.75 - 0.098684 = +0.651316
        hole_y_bottom = -width / 2.0 + inset_width  # = -0.75 + 0.098684 = -0.651316
    
        print(f"[Params] length={length}, width={width}, height={height}")
        print(f"[Params] hole_diameter={hole_diameter}, hole_radius={hole_radius:.6f}")
        print(f"[Params] hole_x={hole_x:.6f}")
        print(f"[Params] hole_y_top={hole_y_top:.6f}, hole_y_bottom={hole_y_bottom:.6f}")
    
        # --- Step 1: Base rectangular box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        print(f"\n[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected:    x={length}, y={width}, z={height}")
        print(f"[Step 1 - Base box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - length) < 1e-4 and abs(bb.ylen - width) < 1e-4 and abs(bb.zlen - height) < 1e-4 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Add two through-holes on the left side ---
        # We select the top face (+Z), set workplane, then push the two hole positions
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_x, hole_y_top), (hole_x, hole_y_bottom)])
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = 2 * math.pi * hole_radius**2 * height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Holes] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.6f} (expected ~{expected_vol2:.6f})")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 2 - Holes] Total faces: {result.faces().size()} (expected: 6 + 2*3 - 2 = 10 for 2 through-holes)")
        print(f"[Step 2 - Holes] Volume check: {'PASS' if abs(vol2 - expected_vol2) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Cyl face check: {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        # Verify hole positions by checking that points inside holes are NOT inside the solid
        solid = result.val()
        # Point at center of top hole, mid-height
        top_hole_center = (hole_x, hole_y_top, 0.0)
        bottom_hole_center = (hole_x, hole_y_bottom, 0.0)
        top_inside = solid.isInside(top_hole_center)
        bottom_inside = solid.isInside(bottom_hole_center)
        print(f"[Step 2 - Holes] Top hole center inside solid: {top_inside} (expected: False)")
        print(f"[Step 2 - Holes] Bottom hole center inside solid: {bottom_inside} (expected: False)")
        print(f"[Step 2 - Holes] Hole position check: {'PASS' if not top_inside and not bottom_inside else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box should still match the original box (holes don't change outer dims)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - length) < TOL, f"X dim: expected {length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - width)  < TOL, f"Y dim: expected {width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, f"Z dim: expected {height}, got {bb_final.zlen}"
    
        # Volume: box minus two cylindrical holes
        vol_final = result.val().Volume()
        hole_vol_total = 2 * math.pi * hole_radius**2 * height
        expected_vol_final = length * width * height - hole_vol_total
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Two cylindrical faces (one per hole)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Hole centers should be outside the solid (i.e., the holes go through)
        solid_final = result.val()
        assert not solid_final.isInside(top_hole_center), \
            f"Top hole center should be outside solid (hole not cut properly)"
        assert not solid_final.isInside(bottom_hole_center), \
            f"Bottom hole center should be outside solid (hole not cut properly)"
    
        # A point well inside the plate (not near holes) should be inside the solid
        interior_point = (0.0, 0.0, 0.0)
        assert solid_final.isInside(interior_point), \
            f"Interior point {interior_point} should be inside solid"
    
        # Hole X position: left side (negative X half)
        assert hole_x < 0, f"Holes should be on left (negative X) side, got hole_x={hole_x}"
    
        # Hole Y positions: symmetric about Y=0
        assert abs(hole_y_top + hole_y_bottom) < TOL, \
            f"Holes should be symmetric about Y=0: top={hole_y_top}, bottom={hole_y_bottom}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] Object: {length} x {width} x {height} box with 2 holes (d={hole_diameter}) on left side")
        print(f"[Final] Hole positions: ({hole_x:.6f}, ±{hole_y_top:.6f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670454/gpt_generated.stl')
