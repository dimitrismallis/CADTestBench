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
        L = 0.47368   # length (X)
        W = 0.31579   # width (Y)
        H = 0.75      # height (Z)
    
        hole_d = 0.196206
        hole_r = hole_d / 2.0
    
        # Top of cylinder is 0.146132 below top surface
        hole_top_offset = 0.146132
        hole_top_z = H - hole_top_offset  # z = 0.603868 from bottom
    
        # Slit parameters
        slit_w = 0.007895   # slit width (X direction)
        slit_depth = 0.196132  # depth from top surface downward
        slit_bottom_z = H - slit_depth  # z = 0.553868
    
        # --- Step 1: Base block, z from 0 to H ---
        result = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H
        print(f"[Step 1 - Base block] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base block] zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f}")
        print(f"[Step 1 - Base block] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base block] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base block] {'PASS' if abs(bb.xlen - L) < 0.001 and abs(bb.ylen - W) < 0.001 and abs(bb.zlen - H) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Circular hole ---
        # Hole centered at (0,0) in XY, from z=0 (bottom) up to z=hole_top_z
        # Build cylinder cutter from z=0 to z=hole_top_z
        # Use centered=(True, True, False) so it starts at z=0
        hole_height = hole_top_z  # 0.603868
    
        cyl_cutter = (
            cq.Workplane("XY")
            .circle(hole_r)
            .extrude(hole_height)
        )
        # .extrude() goes in +Z from the workplane (z=0), so cyl goes from z=0 to z=hole_height
    
        # --- Debug: cyl_cutter ---
        bb_cyl = cyl_cutter.val().BoundingBox()
        cyl_vol_actual = cyl_cutter.val().Volume()
        cyl_vol_expected = math.pi * hole_r**2 * hole_height
        print(f"\n[Step 2 - Cyl cutter] BBox: x={bb_cyl.xlen:.5f}, y={bb_cyl.ylen:.5f}, z={bb_cyl.zlen:.5f}")
        print(f"[Step 2 - Cyl cutter] zmin={bb_cyl.zmin:.5f}, zmax={bb_cyl.zmax:.5f}")
        print(f"[Step 2 - Cyl cutter] Volume: {cyl_vol_actual:.6f}, Expected: {cyl_vol_expected:.6f}")
        print(f"[Step 2 - Cyl cutter] {'PASS' if abs(cyl_vol_actual - cyl_vol_expected) < 0.0001 else 'MISMATCH: cyl volume wrong'}")
    
        result = result.cut(cyl_cutter)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_after_hole = L * W * H - cyl_vol_expected
        print(f"\n[Step 2 - Circular hole] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - Circular hole] Volume: {vol:.6f}, Expected: {expected_vol_after_hole:.6f}")
        print(f"[Step 2 - Circular hole] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 1)")
        print(f"[Step 2 - Circular hole] Total faces: {result.faces().size()}")
        vol_ok = abs(vol - expected_vol_after_hole) < 0.001
        print(f"[Step 2 - Circular hole] {'PASS' if vol_ok else 'MISMATCH: volume wrong'}")
    
        # Verify hole: point inside hole should be outside solid
        hole_mid_z = hole_height / 2.0
        hole_test = (0.0, 0.0, hole_mid_z)
        print(f"[Step 2 - Circular hole] Point in hole {hole_test} isInside: {result.val().isInside(hole_test)} (expected False)")
    
        # --- Step 3: Thin slit ---
        # Slit: width=slit_w in X, from y=0 to y=+W/2 (to the +Y shorter edge)
        # Depth: from z=H (top) down to z=slit_bottom_z
        # The slit connects the top of the circular hole to the shorter edge
        slit_len_y = W / 2.0   # 0.157895
        slit_height = slit_depth  # 0.196132
    
        # Slit center: x=0, y=W/4, z = slit_bottom_z + slit_height/2 = H - slit_height/2
        slit_cx = 0.0
        slit_cy = W / 4.0
        slit_cz = slit_bottom_z + slit_height / 2.0  # = H - slit_height/2
    
        print(f"\n[Step 3 - Slit params] slit_len_y={slit_len_y:.5f}, slit_height={slit_height:.5f}")
        print(f"[Step 3 - Slit params] slit_bottom_z={slit_bottom_z:.5f}, slit_cz={slit_cz:.5f}")
        print(f"[Step 3 - Slit params] Slit y range: [{slit_cy - slit_len_y/2:.5f}, {slit_cy + slit_len_y/2:.5f}]")
        print(f"[Step 3 - Slit params] Slit z range: [{slit_cz - slit_height/2:.5f}, {slit_cz + slit_height/2:.5f}]")
        print(f"[Step 3 - Slit params] Block y range: [{-W/2:.5f}, {W/2:.5f}]")
        print(f"[Step 3 - Slit params] Block z range: [0, {H}]")
    
        # Build slit cutter using workplane approach for reliability
        # Slit goes from z=slit_bottom_z to z=H
        # Create it as a box: x centered at 0, y from 0 to W/2, z from slit_bottom_z to H
        slit_cutter = (
            cq.Workplane("XY")
            .workplane(offset=slit_bottom_z)
            .center(0, slit_cy)
            .rect(slit_w, slit_len_y)
            .extrude(slit_height)
        )
    
        # --- Debug: slit_cutter ---
        bb_slit = slit_cutter.val().BoundingBox()
        slit_vol_actual = slit_cutter.val().Volume()
        slit_vol_expected = slit_w * slit_len_y * slit_height
        print(f"\n[Step 3 - Slit cutter] BBox: x={bb_slit.xlen:.5f}, y={bb_slit.ylen:.5f}, z={bb_slit.zlen:.5f}")
        print(f"[Step 3 - Slit cutter] xmin={bb_slit.xmin:.5f}, xmax={bb_slit.xmax:.5f}")
        print(f"[Step 3 - Slit cutter] ymin={bb_slit.ymin:.5f}, ymax={bb_slit.ymax:.5f}")
        print(f"[Step 3 - Slit cutter] zmin={bb_slit.zmin:.5f}, zmax={bb_slit.zmax:.5f}")
        print(f"[Step 3 - Slit cutter] Volume: {slit_vol_actual:.6f}, Expected: {slit_vol_expected:.6f}")
        print(f"[Step 3 - Slit cutter] {'PASS' if abs(slit_vol_actual - slit_vol_expected) < 0.0001 else 'MISMATCH: slit cutter volume wrong'}")
    
        # Check overlap: a point in the slit cutter that should also be in the block
        overlap_test = (0.0, slit_cy, slit_cz)
        in_slit = slit_cutter.val().isInside(overlap_test)
        in_block = result.val().isInside(overlap_test)
        print(f"[Step 3 - Slit cutter] Overlap test {overlap_test}: in_slit={in_slit}, in_block={in_block}")
    
        vol_before_slit = result.val().Volume()
        result = result.cut(slit_cutter)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"\n[Step 3 - Thin slit] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 3 - Thin slit] Volume before slit: {vol_before_slit:.6f}")
        print(f"[Step 3 - Thin slit] Volume after slit:  {vol:.6f}")
        print(f"[Step 3 - Thin slit] Volume removed by slit: {vol_before_slit - vol:.6f}")
        print(f"[Step 3 - Thin slit] Total faces: {result.faces().size()}")
        print(f"[Step 3 - Thin slit] Cylindrical faces: {result.faces('%Cylinder').size()}")
    
        # Check slit is present
        slit_test_point = (0.0, slit_cy, slit_cz)
        is_inside = result.val().isInside(slit_test_point)
        print(f"[Step 3 - Thin slit] Point in slit {slit_test_point} isInside: {is_inside} (expected False)")
        print(f"[Step 3 - Thin slit] {'PASS' if not is_inside else 'MISMATCH: slit not cut'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box should still match the original block
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Volume checks
        block_vol = L * W * H
        cyl_vol = math.pi * hole_r**2 * hole_height
        actual_vol = result.val().Volume()
        print(f"\n[Final] Volume: {actual_vol:.6f}")
        print(f"[Final] Block vol: {block_vol:.6f}, Cyl vol: {cyl_vol:.6f}")
        assert actual_vol < block_vol, f"Volume should be less than block: {actual_vol} >= {block_vol}"
        assert actual_vol > 0, f"Volume should be positive: {actual_vol}"
    
        # Volume should be approximately block - cylinder - slit (with some overlap tolerance)
        slit_vol = slit_w * slit_len_y * slit_height
        expected_vol_approx = block_vol - cyl_vol - slit_vol
        # Allow 5% tolerance for overlap between slit and hole
        assert abs(actual_vol - expected_vol_approx) / block_vol < 0.05, \
            f"Volume: expected ~{expected_vol_approx:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical face should exist (the hole)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face, got {cyl_faces}"
    
        # The hole should be present: point at center of hole should be outside solid
        hole_test_z = hole_height / 2.0
        hole_test_point = (0.0, 0.0, hole_test_z)
        assert not result.val().isInside(hole_test_point), \
            f"Point {hole_test_point} should be inside hole (outside solid)"
    
        # The slit should be present: point inside slit should be outside solid
        slit_check_point = (0.0, slit_cy, slit_cz)
        assert not result.val().isInside(slit_check_point), \
            f"Point {slit_check_point} should be inside slit (outside solid)"
    
        # A point solidly inside the block (away from hole and slit) should be inside
        solid_test_point = (-L / 4.0, -W / 4.0, H / 4.0)
        assert result.val().isInside(solid_test_point), \
            f"Point {solid_test_point} should be inside solid"
    
        # Top face should exist at z=H
        top_faces = result.faces(">Z").size()
        assert top_faces >= 1, f"Expected top face at z={H}, got {top_faces}"
    
        # Bottom face should exist at z=0
        bot_faces = result.faces("<Z").size()
        assert bot_faces >= 1, f"Expected bottom face at z=0, got {bot_faces}"
    
        print(f"[Final] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00034100/gpt_generated.stl')
