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
        rect_length = 30.0    # length of base rectangle
        rect_width  = 20.0    # width  (length ≈ 1.5 × width)
        base_height = 2.0     # marginal extrusion height
        rod_size    = 2.0     # small square cross-section of rod
        rod_height  = 3 * rect_length  # = 90.0  (3× the length)
    
        # Verify ratio
        print(f"[Params] length/width ratio = {rect_length/rect_width:.3f}  (expected ~1.5)")
        print(f"[Params] rod_height = {rod_height:.1f}  (expected {3*rect_length:.1f})")
    
        # --- Step 1: Base rectangle (marginally extruded) ---
        # Box centered at origin: x in [-15,+15], y in [-10,+10], z in [-1,+1]
        base = cq.Workplane("XY").box(rect_length, rect_width, base_height)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = rect_length * rect_width * base_height
        print(f"\n[Step 1 - Base rectangle]")
        print(f"  BBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"  Expected: {rect_length} x {rect_width} x {base_height}")
        print(f"  Volume: {vol1:.2f}  Expected: {expected_vol1:.2f}")
        print(f"  Faces: {base.faces().size()}  (expected 6 for a box)")
        dim_ok = (abs(bb1.xlen - rect_length) < 0.01 and
                  abs(bb1.ylen - rect_width)  < 0.01 and
                  abs(bb1.zlen - base_height) < 0.01)
        print(f"  {'PASS' if dim_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Small rectangular rod at corner (+15, +10) ---
        # The base box is centered at origin, so its top-right corner is at
        # (rect_length/2, rect_width/2) = (15, 10) in XY.
        # The rod has cross-section rod_size × rod_size, centered at that corner.
        # Rod sits on top of the base (z from base_height/2 to base_height/2 + rod_height).
        corner_x = rect_length / 2.0   # +15
        corner_y = rect_width  / 2.0   # +10
    
        rod = (
            cq.Workplane("XY")
            .workplane(offset=base_height / 2.0)   # start at top surface of base
            .center(corner_x, corner_y)            # move to corner
            .rect(rod_size, rod_size)
            .extrude(rod_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = rod.val().BoundingBox()
        vol2 = rod.val().Volume()
        expected_vol2 = rod_size * rod_size * rod_height
        print(f"\n[Step 2 - Rod]")
        print(f"  BBox: x=[{bb2.xmin:.2f},{bb2.xmax:.2f}], y=[{bb2.ymin:.2f},{bb2.ymax:.2f}], z=[{bb2.zmin:.2f},{bb2.zmax:.2f}]")
        print(f"  BBox dims: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"  Expected dims: {rod_size} x {rod_size} x {rod_height}")
        print(f"  Volume: {vol2:.2f}  Expected: {expected_vol2:.2f}")
        print(f"  Faces: {rod.faces().size()}  (expected 6 for a box)")
        rod_dim_ok = (abs(bb2.xlen - rod_size)   < 0.01 and
                      abs(bb2.ylen - rod_size)   < 0.01 and
                      abs(bb2.zlen - rod_height) < 0.01)
        print(f"  {'PASS' if rod_dim_ok else 'MISMATCH: rod dimensions wrong'}")
    
        # Check rod is positioned at the correct corner
        # Rod center in XY should be at (corner_x, corner_y)
        rod_cx = (bb2.xmin + bb2.xmax) / 2.0
        rod_cy = (bb2.ymin + bb2.ymax) / 2.0
        print(f"  Rod XY center: ({rod_cx:.2f}, {rod_cy:.2f})  Expected: ({corner_x:.2f}, {corner_y:.2f})")
        pos_ok = abs(rod_cx - corner_x) < 0.01 and abs(rod_cy - corner_y) < 0.01
        print(f"  Position: {'PASS' if pos_ok else 'MISMATCH: rod position wrong'}")
    
        # --- Step 3: Union base + rod ---
        result = base.union(rod)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2  # no overlap since rod sits on top
        print(f"\n[Step 3 - Union]")
        print(f"  BBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"  Expected overall z span: {base_height/2 + rod_height:.2f} (from -{base_height/2:.1f} to +{base_height/2 + rod_height:.1f})")
        print(f"  Volume: {vol3:.2f}  Expected: {expected_vol3:.2f}")
        print(f"  Faces: {result.faces().size()}")
        vol_ok = abs(vol3 - expected_vol3) / expected_vol3 < 0.01
        print(f"  Volume: {'PASS' if vol_ok else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb = result.val().BoundingBox()
    
        # X: base spans [-15, +15] = 30 wide; rod is at x=[14,16] so xmax=16
        expected_xlen = rect_length / 2.0 + rod_size / 2.0  # 15 + 1 = 16
        expected_xmin = -rect_length / 2.0                   # -15
        expected_xmax =  rect_length / 2.0 + rod_size / 2.0  # +16
    
        # Y: base spans [-10, +10] = 20 wide; rod is at y=[9,11] so ymax=11
        expected_ylen = rect_width / 2.0 + rod_size / 2.0   # 10 + 1 = 11
        expected_ymin = -rect_width / 2.0                    # -10
        expected_ymax =  rect_width / 2.0 + rod_size / 2.0  # +11
    
        # Z: base from -1 to +1, rod from +1 to +91
        expected_zmin = -base_height / 2.0                   # -1
        expected_zmax =  base_height / 2.0 + rod_height      # +91
    
        assert abs(bb.xmin - expected_xmin) < TOL, f"xmin: expected {expected_xmin}, got {bb.xmin:.3f}"
        assert abs(bb.xmax - expected_xmax) < TOL, f"xmax: expected {expected_xmax}, got {bb.xmax:.3f}"
        assert abs(bb.ymin - expected_ymin) < TOL, f"ymin: expected {expected_ymin}, got {bb.ymin:.3f}"
        assert abs(bb.ymax - expected_ymax) < TOL, f"ymax: expected {expected_ymax}, got {bb.ymax:.3f}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"zmin: expected {expected_zmin}, got {bb.zmin:.3f}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"zmax: expected {expected_zmax}, got {bb.zmax:.3f}"
    
        # Volume check: base + rod (no overlap)
        total_vol = rect_length * rect_width * base_height + rod_size * rod_size * rod_height
        assert abs(result.val().Volume() - total_vol) / total_vol < 0.01, \
            f"Volume: expected {total_vol:.2f}, got {result.val().Volume():.2f}"
    
        # The rod height should be 3× the rectangle length
        assert abs(rod_height - 3 * rect_length) < TOL, \
            f"Rod height: expected {3*rect_length}, got {rod_height}"
    
        # Length ≈ 1.5× width
        assert abs(rect_length / rect_width - 1.5) < 0.01, \
            f"Length/width ratio: expected 1.5, got {rect_length/rect_width:.3f}"
    
        # The rod should be a small cross-section relative to the base
        assert rod_size < rect_width / 4.0, \
            f"Rod cross-section {rod_size} should be small relative to base width {rect_width}"
    
        # Check the rod is at the corner (top face of rod is at zmax)
        top_faces = result.faces(">Z")
        assert top_faces.size() >= 1, "Should have at least one top face"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED")
        print(f"  Base: {rect_length} x {rect_width} x {base_height} mm")
        print(f"  Rod:  {rod_size} x {rod_size} x {rod_height} mm at corner ({corner_x}, {corner_y})")
        print(f"  Total volume: {result.val().Volume():.2f} mm³")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00019066/gpt_generated.stl')
