import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        rect_width  = 0.75   # X dimension
        rect_height = 0.50   # Y dimension
        depth       = 0.25   # Z extrusion depth
        cut_size    = 0.25   # square cutout side length
    
        # The rectangle is centered at origin on XY plane:
        #   X: -0.375 to +0.375
        #   Y: -0.25  to +0.25  (top edge at Y = +0.25)
        #
        # Square cutout:
        #   Top edge at Y = +0.25 (aligns with top edge of rectangle)
        #   Bottom edge at Y = +0.25 - 0.25 = 0.0 (center of rectangle)
        #   Centered horizontally: X = -0.125 to +0.125
        #   Center of cutout: (0, +0.125)
    
        # --- Step 1: Create the base rectangle profile ---
        # Use Sketch API: rectangle then subtract the square cutout
        # Rectangle centered at origin
        # Cutout center at (0, +0.125) relative to rectangle center
    
        cut_center_y = (rect_height / 2) - (cut_size / 2)  # = 0.25 - 0.125 = 0.125
    
        sketch = (
            cq.Sketch()
            .rect(rect_width, rect_height)                          # base rectangle
            .push([(0, cut_center_y)])                              # position cutout center
            .rect(cut_size, cut_size, mode="s")                     # subtract square
        )
    
        # --- Debug: Step 1 ---
        # Extrude a tiny amount to inspect the 2D profile as a solid
        test_solid = cq.Workplane("XY").placeSketch(sketch).extrude(0.001)
        bb_test = test_solid.val().BoundingBox()
        print(f"[Step 1 - Profile] BoundingBox: x={bb_test.xlen:.4f}, y={bb_test.ylen:.4f}, z={bb_test.zlen:.4f}")
        print(f"[Step 1 - Profile] Expected x=0.75, y=0.50")
        print(f"[Step 1 - Profile] {'PASS' if abs(bb_test.xlen - 0.75) < 0.01 and abs(bb_test.ylen - 0.50) < 0.01 else 'MISMATCH: profile dimensions wrong'}")
    
        # --- Step 2: Extrude the profile to depth 0.25 ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Expected volume = (rect area - cutout area) * depth
        # rect area = 0.75 * 0.50 = 0.375
        # cutout area = 0.25 * 0.25 = 0.0625
        # net area = 0.375 - 0.0625 = 0.3125
        # volume = 0.3125 * 0.25 = 0.078125
        expected_vol = (rect_width * rect_height - cut_size * cut_size) * depth
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected: x=0.75, y=0.50, z=0.25")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] BBox PASS" if abs(bb.xlen - 0.75) < 0.01 and abs(bb.ylen - 0.50) < 0.01 and abs(bb.zlen - 0.25) < 0.01 else "[Step 2 - Extrude] BBox MISMATCH")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.001 else 'MISMATCH'}")
    
        # Count faces
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # A rectangle with a rectangular notch extruded:
        # Bottom face: 1 (L-shaped or U-shaped polygon)
        # Top face: 1
        # Outer sides: 4 (left, right, bottom, and two sides of top)
        # Wait - the cutout is on the top edge, so the outer boundary has:
        #   bottom edge, left edge, top-left portion, cutout left side, cutout bottom, cutout right side, top-right portion, right edge
        # That's 8 outer edges → 8 side faces + top + bottom = 10 faces
        # But the cutout goes to the top edge, so the top face of the cutout is open (no face there)
        # Actually the cutout removes material from the top, so:
        # - Bottom face (full rectangle bottom): 1
        # - Top face (L-shape with notch): 1 (but it's the remaining top area, two rectangles)
        # Actually the top face will be split into two parts (left and right of the notch)
        # Let me just report and check after
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected ~10)")
    
        # Check cutout is present by checking a point inside the cutout region is NOT inside the solid
        solid_shape = result.val()
        # Point inside the cutout (at mid-depth): (0, 0.2, 0.125)
        point_in_cutout = (0, 0.2, 0.125)
        point_in_solid  = (0.3, 0.0, 0.125)
        print(f"[Step 2 - Extrude] Point in cutout {point_in_cutout} isInside: {solid_shape.isInside(point_in_cutout)} (expected False)")
        print(f"[Step 2 - Extrude] Point in solid  {point_in_solid} isInside: {solid_shape.isInside(point_in_solid)} (expected True)")
    
        # --- Final object verification ---
        TOL = 0.005
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - rect_width) < TOL, f"X extent: expected {rect_width}, got {bb.xlen}"
        assert abs(bb.ylen - rect_height) < TOL, f"Y extent: expected {rect_height}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Z extent: expected {depth}, got {bb.zlen}"
    
        # Volume
        expected_vol = (rect_width * rect_height - cut_size * cut_size) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.001, f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Cutout verification: point inside cutout region should NOT be inside solid
        solid_shape = result.val()
        assert not solid_shape.isInside((0, 0.20, 0.125)), \
            "Point (0, 0.20, 0.125) should be inside the cutout (not in solid)"
    
        # Point in solid body should be inside
        assert solid_shape.isInside((0.30, 0.0, 0.125)), \
            "Point (0.30, 0.0, 0.125) should be inside the solid"
    
        # Cutout top edge aligns with top of rectangle (both at Y = +0.25)
        assert abs(bb.ymax - rect_height / 2) < TOL, \
            f"Top of bounding box: expected {rect_height/2}, got {bb.ymax}"
    
        # Cutout bottom at Y = 0 (center of rectangle)
        # Verify point just below cutout (Y slightly below 0) is inside solid
        assert solid_shape.isInside((0, -0.05, 0.125)), \
            "Point (0, -0.05, 0.125) should be inside the solid (below cutout)"
    
        # Verify point just above cutout bottom (Y slightly above 0) is NOT inside solid
        assert not solid_shape.isInside((0, 0.05, 0.125)), \
            "Point (0, 0.05, 0.125) should be inside the cutout (not in solid)"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681999/gpt_generated.stl')
