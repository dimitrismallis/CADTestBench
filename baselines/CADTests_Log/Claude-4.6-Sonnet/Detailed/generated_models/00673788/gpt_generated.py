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
        sq_side = 1.5
        height = 0.09375
        tri_bottom = 1.125   # along bottom edge
        tri_right = 1.3125   # along right edge
    
        # Box centered at origin: X from -0.75 to 0.75, Y from -0.75 to 0.75, Z from 0 to height
        # Using centered=(True, True, False) so Z starts at 0
        half = sq_side / 2.0  # 0.75
    
        # Bottom-right corner: (0.75, -0.75)
        # Triangle vertices (in XY plane):
        #   P1 = bottom-right corner = (0.75, -0.75)  [right angle here]
        #   P2 = along bottom edge leftward 1.125 units = (0.75 - 1.125, -0.75) = (-0.375, -0.75)
        #   P3 = along right edge upward 1.3125 units = (0.75, -0.75 + 1.3125) = (0.75, 0.5625)
    
        p1 = (half, -half)                        # (0.75, -0.75)
        p2 = (half - tri_bottom, -half)           # (-0.375, -0.75)
        p3 = (half, -half + tri_right)            # (0.75, 0.5625)
    
        print(f"[Params] Square: {sq_side} x {sq_side} x {height}")
        print(f"[Params] Triangle vertices: P1={p1}, P2={p2}, P3={p3}")
        print(f"[Params] Triangle legs: bottom={tri_bottom}, right={tri_right}")
    
        # --- Step 1: Create the base box ---
        result = cq.Workplane("XY").box(sq_side, sq_side, height, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = sq_side * sq_side * height
        print(f"\n[Step 1 - Base box] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base box] Expected: {sq_side} x {sq_side} x {height}")
        print(f"[Step 1 - Base box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}")
        print(f"[Step 1 - Base box] ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}")
        print(f"[Step 1 - Base box] zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - sq_side) < 0.001 and abs(bb.ylen - sq_side) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the triangle cutter ---
        # Build the triangle as a 2D wire on the XY plane, then extrude it
        # We'll use a Workplane at Z=0 and draw the triangle polygon
        triangle_cutter = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = triangle_cutter.val().BoundingBox()
        tri_area = 0.5 * tri_bottom * tri_right
        tri_vol = tri_area * height
        actual_tri_vol = triangle_cutter.val().Volume()
        print(f"\n[Step 2 - Triangle cutter] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Triangle cutter] Expected xlen={tri_bottom:.5f}, ylen={tri_right:.5f}, zlen={height:.5f}")
        print(f"[Step 2 - Triangle cutter] Volume: {actual_tri_vol:.6f} (expected: {tri_vol:.6f})")
        print(f"[Step 2 - Triangle cutter] Faces: {triangle_cutter.faces().size()} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Triangle cutter] xmin={bb2.xmin:.4f}, xmax={bb2.xmax:.4f}")
        print(f"[Step 2 - Triangle cutter] ymin={bb2.ymin:.4f}, ymax={bb2.ymax:.4f}")
        print(f"[Step 2 - Triangle cutter] zmin={bb2.zmin:.4f}, zmax={bb2.zmax:.4f}")
        print(f"[Step 2 - Triangle cutter] {'PASS' if abs(actual_tri_vol - tri_vol) < 0.001 else 'MISMATCH: triangle volume wrong'}")
    
        # --- Step 3: Cut the triangle from the box ---
        result = result.cut(triangle_cutter)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_final_vol = (sq_side * sq_side - 0.5 * tri_bottom * tri_right) * height
        print(f"\n[Step 3 - After cut] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - After cut] Volume: {vol3:.6f} (expected: {expected_final_vol:.6f})")
        print(f"[Step 3 - After cut] Faces: {result.faces().size()}")
        print(f"[Step 3 - After cut] xmin={bb3.xmin:.4f}, xmax={bb3.xmax:.4f}")
        print(f"[Step 3 - After cut] ymin={bb3.ymin:.4f}, ymax={bb3.ymax:.4f}")
        print(f"[Step 3 - After cut] zmin={bb3.zmin:.4f}, zmax={bb3.zmax:.4f}")
        print(f"[Step 3 - After cut] {'PASS' if abs(vol3 - expected_final_vol) < 0.001 else 'MISMATCH: final volume wrong'}")
    
        # Verify the bottom-right corner is gone (point inside triangle should be outside solid)
        # Test point near bottom-right corner (inside triangle region)
        test_inside_tri = result.val().isInside(cq.Vector(0.6, -0.6, height / 2))
        test_outside_tri = result.val().isInside(cq.Vector(-0.5, 0.5, height / 2))
        print(f"\n[Step 3 - Topology check] Point (0.6,-0.6) inside solid (should be False): {test_inside_tri}")
        print(f"[Step 3 - Topology check] Point (-0.5,0.5) inside solid (should be True): {test_outside_tri}")
        print(f"[Step 3 - Topology check] {'PASS' if not test_inside_tri and test_outside_tri else 'MISMATCH: topology wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box: the cut removes part of the bottom-right, but overall bbox should still be 1.5 x 1.5 x height
        # because the triangle doesn't remove the full extent in X or Y
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - sq_side) < TOL, f"X extent: expected {sq_side}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - sq_side) < TOL, f"Y extent: expected {sq_side}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, f"Z extent: expected {height}, got {bb_final.zlen}"
    
        # Bounding box corners
        assert abs(bb_final.xmin - (-half)) < TOL, f"xmin: expected {-half}, got {bb_final.xmin}"
        assert abs(bb_final.xmax - half) < TOL, f"xmax: expected {half}, got {bb_final.xmax}"
        assert abs(bb_final.ymin - (-half)) < TOL, f"ymin: expected {-half}, got {bb_final.ymin}"
        assert abs(bb_final.ymax - half) < TOL, f"ymax: expected {half}, got {bb_final.ymax}"
        assert abs(bb_final.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - height) < TOL, f"zmax: expected {height}, got {bb_final.zmax}"
    
        # Volume: square area minus triangle area, times height
        sq_area = sq_side * sq_side
        tri_area = 0.5 * tri_bottom * tri_right
        expected_vol_final = (sq_area - tri_area) * height
        actual_vol_final = result.val().Volume()
        assert abs(actual_vol_final - expected_vol_final) < TOL, \
            f"Volume: expected {expected_vol_final:.6f}, got {actual_vol_final:.6f}"
    
        # Topology: bottom-right corner region (inside triangle) should be outside the solid
        assert not result.val().isInside(cq.Vector(0.6, -0.6, height / 2)), \
            "Point (0.6,-0.6) should be outside solid (in triangle cutout)"
        assert not result.val().isInside(cq.Vector(0.7, -0.7, height / 2)), \
            "Point (0.7,-0.7) should be outside solid (in triangle cutout)"
    
        # Topology: top-left region should be inside the solid
        assert result.val().isInside(cq.Vector(-0.5, 0.5, height / 2)), \
            "Point (-0.5,0.5) should be inside solid"
        assert result.val().isInside(cq.Vector(-0.6, -0.6, height / 2)), \
            "Point (-0.6,-0.6) should be inside solid (not in triangle)"
        assert result.val().isInside(cq.Vector(0.0, 0.0, height / 2)), \
            "Center point should be inside solid"
    
        # Face count: original box has 6 faces; cutting a triangle adds 1 slanted face
        # and removes parts of 2 faces (bottom and right), net result = 7 faces
        face_count = result.faces().size()
        print(f"\n[Final] Face count: {face_count} (expected: 7)")
        assert face_count == 7, f"Face count: expected 7, got {face_count}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] Volume: {actual_vol_final:.6f}")
        print(f"[Final] BBox: {bb_final.xlen:.5f} x {bb_final.ylen:.5f} x {bb_final.zlen:.5f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00673788/gpt_generated.stl')
