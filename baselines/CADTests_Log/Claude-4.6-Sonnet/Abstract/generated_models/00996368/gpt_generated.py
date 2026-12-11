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
        rect_length = 60.0   # X direction
        rect_width  = 30.0   # Y direction
        extrude_h   = 10.0   # Z direction
    
        # Semi-hexagon: base = 2/3 of rect_length = 40
        semi_hex_base = (2.0 / 3.0) * rect_length  # = 40.0
        # For a regular hexagon with side s, the flat-to-flat span = s*sqrt(3)
        # We treat the base as 2*s (vertex-to-vertex across the flat cut)
        # So s = semi_hex_base / 2 = 20
        s = semi_hex_base / 2.0  # side length = 20
        # Height of semi-hexagon = s * sqrt(3) / 2 ... wait
        # Actually for a regular hexagon with side s:
        #   - vertex-to-vertex (diameter) = 2s
        #   - flat-to-flat = s*sqrt(3)
        # Semi-hexagon (top half): base = 2s, height = s*sqrt(3)/2
        # But the 3 outer edges each have length s
        # The 3 points of the semi-hexagon (above the base):
        #   Left base: (0, 0)
        #   Right base: (2s, 0)
        #   Left mid: (s/2, s*sqrt(3)/2)   -- wait, let me recalculate
        # For a regular hexagon centered at origin, vertices at angles 0,60,120,180,240,300 degrees
        # Top half vertices (above flat cut at y=0):
        #   (-s, 0), (-s/2, s*sqrt(3)/2), (s/2, s*sqrt(3)/2), (s, 0)
        # So the semi-hexagon has 4 points: base left, mid-left, mid-right, base right
        # with 3 outer edges (left-side, top, right-side) each of length s
        hex_height = s * math.sqrt(3) / 2.0  # height of semi-hexagon
    
        print(f"[Params] rect_length={rect_length}, rect_width={rect_width}")
        print(f"[Params] semi_hex_base={semi_hex_base}, s={s}, hex_height={hex_height:.4f}")
    
        # --- Step 1: Build the combined 2D profile as a closed wire ---
        # Layout in XY plane:
        # Rectangle occupies X: [0, 60], Y: [0, 30]
        # Semi-hexagon is attached to the TOP edge (Y=30), starting at X=0, spanning X=[0,40]
        # Semi-hexagon bumps UPWARD (Y > 30)
        #
        # Profile vertices (going counter-clockwise):
        # Start at bottom-left of rectangle: (0, 0)
        # -> bottom-right: (60, 0)
        # -> top-right: (60, 30)
        # -> top edge right portion end (where semi-hex ends): (40, 30)  -- but semi-hex starts at x=0
        # Wait: semi-hex starts at one end (left end, x=0) and spans 40 units to x=40
        # So the top edge from x=40 to x=60 is a straight line (part of rectangle top)
        # The semi-hex goes from x=0 to x=40, bumping upward
        #
        # Semi-hexagon vertices (relative to attachment at y=30):
        #   Base left:  (0, 30)
        #   Mid-left:   (s, 30 + hex_height)  = (20, 30 + hex_height)
        #   Mid-right:  (2s, 30 + hex_height) -- wait, that's wrong
        #
        # Let me redo: semi-hexagon base from (0,30) to (40,30)
        # The 3 outer points going from left to right:
        #   (0, 30) -> (s/2, 30+hex_height) -> (3s/2, 30+hex_height) -> (2s, 30)
        # where 2s = 40, s = 20
        # So: (0,30) -> (10, 30+hex_height) -> (30, 30+hex_height) -> (40, 30)
        # Each segment length = s = 20 ✓
    
        # Actually for a regular hexagon with side s=20:
        # The semi-hexagon (top half) has vertices:
        # Left base: (0, 30)
        # Upper-left: (s/2, 30 + s*sqrt(3)/2) = (10, 30 + 17.32)
        # Upper-right: (3s/2, 30 + s*sqrt(3)/2) = (30, 30 + 17.32)
        # Right base: (2s, 30) = (40, 30)
        # Each of the 3 outer edges has length s=20 ✓
    
        p0 = (0.0, 0.0)                          # bottom-left
        p1 = (rect_length, 0.0)                  # bottom-right  (60, 0)
        p2 = (rect_length, rect_width)           # top-right     (60, 30)
        p3 = (semi_hex_base, rect_width)         # top edge, right end of semi-hex (40, 30)
        p4 = (3*s/2, rect_width + hex_height)   # upper-right of semi-hex (30, 30+17.32)
        p5 = (s/2, rect_width + hex_height)     # upper-left of semi-hex  (10, 30+17.32)
        p6 = (0.0, rect_width)                  # top-left of rectangle   (0, 30)
    
        print(f"[Step 1] Profile vertices:")
        for i, p in enumerate([p0,p1,p2,p3,p4,p5,p6]):
            print(f"  p{i} = {p}")
    
        # Build the profile using Workplane line drawing
        profile = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .lineTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .lineTo(*p4)
            .lineTo(*p5)
            .lineTo(*p6)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        print(f"[Step 1 - Profile] Wire type: {type(wire)}")
        bb = wire.BoundingBox()
        print(f"[Step 1 - Profile] BoundingBox: x=[{bb.xmin:.2f},{bb.xmax:.2f}] xlen={bb.xlen:.2f}")
        print(f"[Step 1 - Profile] BoundingBox: y=[{bb.ymin:.2f},{bb.ymax:.2f}] ylen={bb.ylen:.2f}")
        expected_xlen = rect_length
        expected_ylen = rect_width + hex_height
        print(f"[Step 1 - Profile] Expected xlen={expected_xlen:.2f}, ylen={expected_ylen:.2f}")
        print(f"[Step 1 - Profile] {'PASS' if abs(bb.xlen - expected_xlen) < 0.01 and abs(bb.ylen - expected_ylen) < 0.01 else 'MISMATCH: profile bounds wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={rect_length:.2f}, y={rect_width + hex_height:.2f}, z={extrude_h:.2f}")
    
        # Volume: rectangle area + semi-hexagon area, times extrude height
        rect_area = rect_length * rect_width
        # Semi-hexagon area = (3*sqrt(3)/4) * s^2 * ... 
        # Actually area of regular hexagon = (3*sqrt(3)/2)*s^2
        # Semi-hexagon = half of that = (3*sqrt(3)/4)*s^2
        semi_hex_area = (3.0 * math.sqrt(3) / 4.0) * s**2
        total_area = rect_area + semi_hex_area
        expected_vol = total_area * extrude_h
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] rect_area={rect_area:.2f}, semi_hex_area={semi_hex_area:.2f}")
        print(f"[Step 2 - Extrude] Expected volume={expected_vol:.2f}, Actual volume={actual_vol:.2f}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # Expected faces: bottom(1) + top(1) + 6 side faces (5 rect sides + 3 semi-hex sides - shared edge)
        # Profile has 7 edges -> 7 side faces + 2 end faces = 9 total
        print(f"[Step 2 - Extrude] Expected faces: 9 (7 sides + 2 caps)")
        print(f"[Step 2 - Extrude] Face count {'PASS' if face_count == 9 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_f = result.val().BoundingBox()
    
        assert abs(bb_f.xlen - rect_length) < TOL, \
            f"X length: expected {rect_length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - (rect_width + hex_height)) < TOL, \
            f"Y length: expected {rect_width + hex_height:.4f}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - extrude_h) < TOL, \
            f"Z length: expected {extrude_h}, got {bb_f.zlen:.4f}"
    
        # Volume check
        rect_area = rect_length * rect_width
        semi_hex_area = (3.0 * math.sqrt(3) / 4.0) * s**2
        expected_vol = (rect_area + semi_hex_area) * extrude_h
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 7 profile edges -> 7 side faces + 2 cap faces = 9
        assert result.faces().size() == 9, \
            f"Face count: expected 9, got {result.faces().size()}"
    
        # Bottom face at z=0, top cap at z=extrude_h
        assert abs(result.faces("<Z").val().BoundingBox().zmin) < TOL, \
            f"Bottom face not at z=0"
        assert abs(result.faces(">Z").val().BoundingBox().zmax - extrude_h) < TOL, \
            f"Top face not at z={extrude_h}"
    
        # The semi-hexagon region: check that a point inside it is inside the solid
        # Point at (10, rect_width + hex_height/2, extrude_h/2) should be inside
        test_pt = (10.0, rect_width + hex_height / 2.0, extrude_h / 2.0)
        solid_shape = result.val()
        assert solid_shape.isInside(test_pt), \
            f"Point {test_pt} should be inside the semi-hex region but is not"
    
        # Point outside the semi-hex region (beyond x=40 at the hex height) should be outside
        test_pt_out = (50.0, rect_width + hex_height / 2.0, extrude_h / 2.0)
        assert not solid_shape.isInside(test_pt_out), \
            f"Point {test_pt_out} should be outside the solid but is inside"
    
        print("\n[Final] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00996368/gpt_generated.stl')
