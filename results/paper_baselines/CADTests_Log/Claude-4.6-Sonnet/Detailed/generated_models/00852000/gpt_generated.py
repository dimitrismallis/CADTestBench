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
        TOL = 1e-3
    
        # --- Parameters ---
        sq_side   = 0.830095
        sq_height = 0.1703531
    
        inner_side  = 0.676879
        inner_depth = 0.105467
    
        center_diam   = 0.327945
        center_height = 0.105467
    
        corner_diam   = 0.25606
        corner_height = 0.094448
    
        # Corner circle center offset from box center
        corner_offset = sq_side / 2.0 - corner_diam / 2.0
        print(f"[Params] corner_offset = {corner_offset:.6f}")
        print(f"[Params] sq_side/2 = {sq_side/2:.6f}, corner_diam/2 = {corner_diam/2:.6f}")
        print(f"[Params] top wall thickness = {sq_height - inner_depth:.6f}")
    
        # --- Step 1: Base square box ---
        # centered=(True, True, False) → box sits on XY plane, z=0 to z=sq_height
        result = (
            cq.Workplane("XY")
            .box(sq_side, sq_side, sq_height, centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = sq_side * sq_side * sq_height
        print(f"\n[Step 1 - Base box] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected: {sq_side:.6f} x {sq_side:.6f} x {sq_height:.6f}")
        print(f"[Step 1 - Base box] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base box] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - sq_side) < TOL and abs(bb.ylen - sq_side) < TOL and abs(bb.zlen - sq_height) < TOL else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Hollow out inside by cutting from the BOTTOM upward ---
        # "Without removing the top" → cut from bottom face inward (upward)
        # Use invert=True on the bottom face workplane so normal points INTO the solid (upward)
        # Then cutBlind cuts downward from that inverted workplane = upward into solid
        # Actually with invert=True, the workplane normal flips to point up (+Z),
        # so cutBlind(depth) cuts in the -Z direction of the workplane = downward in world = wrong
        # 
        # Better approach: use the TOP face workplane and cutBlind going DOWN,
        # but offset the workplane so we don't remove the top face.
        # 
        # Simplest correct approach: 
        # Select bottom face (<Z), workplane(invert=True) makes normal point UP (+Z world),
        # then rect + extrude with combine="cut" will extrude in +Z direction = into the solid. ✓
        result = (
            result
            .faces("<Z").workplane(invert=True)
            .rect(inner_side, inner_side)
            .extrude(inner_depth, combine="cut")
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        outer_vol = sq_side * sq_side * sq_height
        inner_vol = inner_side * inner_side * inner_depth
        expected_vol2 = outer_vol - inner_vol
        print(f"\n[Step 2 - Hollow] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hollow] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Hollow] Faces: {result.faces().size()} (expected ~14)")
        print(f"[Step 2 - Hollow] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        print(f"[Step 2 - Hollow] {'PASS' if abs(vol2 - expected_vol2) < TOL else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Center circle boss from bottom, height = center_height ---
        # A solid cylinder at center (0,0), from z=0 upward by center_height
        # This is ADDED to the shape (union), filling part of the hollow
        # Use bottom face workplane with invert=True so extrude goes upward (+Z)
        result = (
            result
            .faces("<Z").workplane(invert=True)
            .circle(center_diam / 2.0)
            .extrude(center_height, combine=True)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        cyl_vol = math.pi * (center_diam / 2.0) ** 2 * center_height
        expected_vol3 = expected_vol2 + cyl_vol
        print(f"\n[Step 3 - Center boss] BBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Center boss] Volume: {vol3:.6f}, Expected ~{expected_vol3:.6f}")
        print(f"[Step 3 - Center boss] Faces: {result.faces().size()}")
        print(f"[Step 3 - Center boss] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        print(f"[Step 3 - Center boss] {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.05 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Four corner circles on TOP of the square ---
        # Positioned near each corner, symmetrically
        corner_positions = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            (-corner_offset, -corner_offset),
            ( corner_offset, -corner_offset),
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(corner_positions)
            .circle(corner_diam / 2.0)
            .extrude(corner_height, combine=True)
        )
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        corner_cyl_vol = 4 * math.pi * (corner_diam / 2.0) ** 2 * corner_height
        expected_vol4 = expected_vol3 + corner_cyl_vol
        expected_zlen = sq_height + corner_height
        print(f"\n[Step 4 - Corner bosses] BBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Corner bosses] Volume: {vol4:.6f}, Expected ~{expected_vol4:.6f}")
        print(f"[Step 4 - Corner bosses] Faces: {result.faces().size()}")
        print(f"[Step 4 - Corner bosses] zmin={bb4.zmin:.6f}, zmax={bb4.zmax:.6f}")
        print(f"[Step 4 - Corner bosses] Z extent: {bb4.zlen:.6f}, Expected: {expected_zlen:.6f}")
        print(f"[Step 4 - Corner bosses] {'PASS' if abs(bb4.zlen - expected_zlen) < TOL else 'MISMATCH: Z extent wrong'}")
    
        # --- Final object verification ---
        final_bb = result.val().BoundingBox()
        final_vol = result.val().Volume()
    
        # Bounding box X and Y
        assert abs(final_bb.xlen - sq_side) < TOL, \
            f"X extent: expected {sq_side}, got {final_bb.xlen}"
        assert abs(final_bb.ylen - sq_side) < TOL, \
            f"Y extent: expected {sq_side}, got {final_bb.ylen}"
    
        # Z: box from 0 to sq_height, corner bosses add corner_height on top
        expected_total_z = sq_height + corner_height
        assert abs(final_bb.zlen - expected_total_z) < TOL, \
            f"Z extent: expected {expected_total_z}, got {final_bb.zlen}"
    
        # Z starts at 0 (bottom of box)
        assert abs(final_bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {final_bb.zmin}"
    
        # Z max = sq_height + corner_height
        assert abs(final_bb.zmax - expected_total_z) < TOL, \
            f"Z max: expected {expected_total_z}, got {final_bb.zmax}"
    
        # Volume check
        outer_vol_f  = sq_side * sq_side * sq_height
        inner_vol_f  = inner_side * inner_side * inner_depth
        cyl_vol_f    = math.pi * (center_diam / 2.0) ** 2 * center_height
        corner_vol_f = 4 * math.pi * (corner_diam / 2.0) ** 2 * corner_height
        expected_final_vol = outer_vol_f - inner_vol_f + cyl_vol_f + corner_vol_f
        print(f"\n[Final] Volume: {final_vol:.6f}, Expected: {expected_final_vol:.6f}")
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.05, \
            f"Volume: expected ~{expected_final_vol:.6f}, got {final_vol:.6f}"
    
        # Cylindrical faces: 1 center boss + 4 corner bosses = 5
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces: {cyl_faces} (expected 5)")
        assert cyl_faces == 5, f"Cylindrical faces: expected 5, got {cyl_faces}"
    
        # Hollow check: point inside hollow region should NOT be inside solid
        # Hollow is from z=0 to z=inner_depth, centered, away from center boss
        hollow_test_point = (0.3, 0.3, inner_depth / 2.0)
        is_inside = result.val().isInside(hollow_test_point)
        print(f"[Final] Hollow point {hollow_test_point} inside solid: {is_inside} (expected False)")
        assert not is_inside, f"Point {hollow_test_point} should be in the hollow (not inside solid)"
    
        # Wall check: point in the solid wall should be inside
        wall_test_point = (sq_side / 2.0 - 0.01, 0.0, inner_depth / 2.0)
        is_wall_inside = result.val().isInside(wall_test_point)
        print(f"[Final] Wall point {wall_test_point} inside solid: {is_wall_inside} (expected True)")
        assert is_wall_inside, f"Wall point {wall_test_point} should be inside the solid"
    
        # Center boss check: point at center, z = center_height/2 should be inside
        boss_test_point = (0.0, 0.0, center_height / 2.0)
        is_boss_inside = result.val().isInside(boss_test_point)
        print(f"[Final] Boss point {boss_test_point} inside solid: {is_boss_inside} (expected True)")
        assert is_boss_inside, f"Center boss point {boss_test_point} should be inside the solid"
    
        # Top wall check: point above inner_depth but below sq_height at center should be inside solid
        top_wall_point = (0.0, 0.0, sq_height - 0.01)
        is_top_wall = result.val().isInside(top_wall_point)
        print(f"[Final] Top wall point {top_wall_point} inside solid: {is_top_wall} (expected True)")
        assert is_top_wall, f"Top wall point {top_wall_point} should be inside the solid"
    
        # Corner boss check
        corner_boss_test = (corner_offset, corner_offset, sq_height + corner_height / 2.0)
        is_corner_inside = result.val().isInside(corner_boss_test)
        print(f"[Final] Corner boss point {corner_boss_test} inside solid: {is_corner_inside} (expected True)")
        assert is_corner_inside, f"Corner boss point {corner_boss_test} should be inside the solid"
    
        print("\n[Final] All assertions PASSED!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00852000/gpt_generated.stl')
