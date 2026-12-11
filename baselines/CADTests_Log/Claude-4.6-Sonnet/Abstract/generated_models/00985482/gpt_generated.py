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
        # Outer trapezoid (isosceles): bottom_w=60, top_w=40, trap_h=30, extrude_depth=10
        outer_bot_w = 60.0
        outer_top_w = 40.0
        trap_h      = 30.0
        depth       = 10.0
    
        # Inner trapezoid (hole): proportionally smaller, centered
        inner_bot_w = 45.0
        inner_top_w = 28.0
        inner_h     = 20.0
    
        # --- Step 1: Build outer trapezoid profile using Sketch API ---
        # Vertices (centered at origin):
        # Bottom-left, Bottom-right, Top-right, Top-left
        ob_half = outer_bot_w / 2.0
        ot_half = outer_top_w / 2.0
        th_half = trap_h / 2.0
    
        outer_pts = [
            (-ob_half, -th_half),   # bottom-left
            ( ob_half, -th_half),   # bottom-right
            ( ot_half,  th_half),   # top-right
            (-ot_half,  th_half),   # top-left
        ]
    
        outer_sketch = (
            cq.Sketch()
            .polygon(outer_pts)
        )
    
        result = cq.Workplane("XY").placeSketch(outer_sketch).extrude(depth)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_approx = ((outer_bot_w + outer_top_w) / 2.0) * trap_h * depth
        print(f"[Step 1 - Outer Trapezoid Extrude]")
        print(f"  BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"  Expected approx: x={outer_bot_w:.2f}, y={trap_h:.2f}, z={depth:.2f}")
        print(f"  Volume: {vol:.2f}, Expected approx: {expected_vol_approx:.2f}")
        print(f"  Faces: {result.faces().size()}")
        print(f"  {'PASS' if abs(bb.xlen - outer_bot_w) < 0.1 and abs(bb.ylen - trap_h) < 0.1 and abs(bb.zlen - depth) < 0.1 else 'MISMATCH: bounding box wrong'}")
    
        # --- Step 2: Build inner trapezoid (hole) profile ---
        ib_half = inner_bot_w / 2.0
        it_half = inner_top_w / 2.0
        ih_half = inner_h / 2.0
    
        inner_pts = [
            (-ib_half, -ih_half),   # bottom-left
            ( ib_half, -ih_half),   # bottom-right
            ( it_half,  ih_half),   # top-right
            (-it_half,  ih_half),   # top-left
        ]
    
        inner_sketch = (
            cq.Sketch()
            .polygon(inner_pts)
        )
    
        # --- Debug: Step 2 (sketch only, no geometry yet) ---
        print(f"[Step 2 - Inner Trapezoid Sketch]")
        print(f"  Inner bottom width: {inner_bot_w}, top width: {inner_top_w}, height: {inner_h}")
        print(f"  Inner is smaller than outer: {inner_bot_w < outer_bot_w and inner_top_w < outer_top_w and inner_h < trap_h}")
        print(f"  {'PASS' if inner_bot_w < outer_bot_w and inner_top_w < outer_top_w and inner_h < trap_h else 'MISMATCH: inner not smaller'}")
    
        # --- Step 3: Cut the inner trapezoid through the solid ---
        # Place the inner sketch on the top face and cut through all
        result = (
            result
            .faces(">Z").workplane()
            .placeSketch(inner_sketch)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol_after = result.val().Volume()
        inner_vol_approx = ((inner_bot_w + inner_top_w) / 2.0) * inner_h * depth
        expected_vol_after = expected_vol_approx - inner_vol_approx
        print(f"[Step 3 - Trapezoidal Hole Cut]")
        print(f"  BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"  Volume after cut: {vol_after:.2f}")
        print(f"  Expected approx volume: {expected_vol_after:.2f}")
        print(f"  Volume reduced: {vol_after < vol:.2f}")
        print(f"  Faces: {result.faces().size()}")
        # Check that a point inside the hole is NOT inside the solid
        hole_test_pt = (0, 0, depth / 2.0)
        is_inside = result.val().isInside(hole_test_pt)
        print(f"  Point at hole center {hole_test_pt} is inside solid: {is_inside} (expected: False)")
        print(f"  {'PASS' if not is_inside else 'MISMATCH: hole center should be empty'}")
    
        # Check that a point in the solid wall IS inside
        wall_test_pt = (outer_bot_w / 2.0 - 2.0, -trap_h / 2.0 + 2.0, depth / 2.0)
        is_wall_inside = result.val().isInside(wall_test_pt)
        print(f"  Point in wall {wall_test_pt} is inside solid: {is_wall_inside} (expected: True)")
        print(f"  {'PASS' if is_wall_inside else 'MISMATCH: wall point should be inside solid'}")
    
        # --- Final object verification ---
        TOL = 0.5  # tolerance for approximate checks
    
        # Bounding box should match outer trapezoid
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - outer_bot_w) < TOL, \
            f"X extent: expected {outer_bot_w}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - trap_h) < TOL, \
            f"Y extent: expected {trap_h}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z extent: expected {depth}, got {bb.zlen:.3f}"
    
        # Volume should be less than solid trapezoid (hole removed material)
        vol_final = result.val().Volume()
        solid_vol = ((outer_bot_w + outer_top_w) / 2.0) * trap_h * depth
        assert vol_final < solid_vol, \
            f"Volume should be less than solid ({solid_vol:.2f}), got {vol_final:.2f}"
    
        # Volume should be positive (solid still exists)
        assert vol_final > 0, f"Volume should be positive, got {vol_final:.2f}"
    
        # Volume should be approximately solid minus hole
        inner_vol = ((inner_bot_w + inner_top_w) / 2.0) * inner_h * depth
        expected_vol = solid_vol - inner_vol
        assert abs(vol_final - expected_vol) / expected_vol < 0.05, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol_final:.2f}"
    
        # The hole center should NOT be inside the solid
        assert not result.val().isInside((0, 0, depth / 2.0)), \
            "Center of hole should be empty (not inside solid)"
    
        # A point in the outer wall should be inside the solid
        assert result.val().isInside((outer_bot_w / 2.0 - 2.0, -trap_h / 2.0 + 2.0, depth / 2.0)), \
            "Wall point should be inside solid"
    
        # Should have more than 6 faces (box has 6; trapezoid with hole has more)
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count should be > 6 (has trapezoidal hole), got {face_count}"
    
        # Should have planar faces only (no cylinders — trapezoid is all flat)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"No cylindrical faces expected (all planar trapezoid), got {cyl_faces}"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED")
        print(f"  Outer trapezoid: bot={outer_bot_w}, top={outer_top_w}, h={trap_h}, depth={depth}")
        print(f"  Inner hole:      bot={inner_bot_w}, top={inner_top_w}, h={inner_h}")
        print(f"  Final volume: {vol_final:.2f} (solid={solid_vol:.2f}, hole={inner_vol:.2f})")
        print(f"  Face count: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00985482/gpt_generated.stl')
