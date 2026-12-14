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
        sq_side   = 40.0   # square block side length
        sq_height = 20.0   # square block height
        hole_r    = 8.0    # hole radius (inner radius of pipe)
        pipe_or   = 10.0   # pipe outer radius (slightly bigger than inner)
        pipe_h    = 18.0   # pipe height (almost same as block height)
    
        # ---------------------------------------------------------------
        # Step 1: Create the square block (40 x 40 x 20 mm)
        # ---------------------------------------------------------------
        block = cq.Workplane("XY").rect(sq_side, sq_side).extrude(sq_height)
    
        # --- Debug: Step 1 ---
        bb = block.val().BoundingBox()
        vol = block.val().Volume()
        expected_vol = sq_side * sq_side * sq_height
        print(f"[Step 1 - Square Block] BBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Square Block] Expected: {sq_side} x {sq_side} x {sq_height}")
        print(f"[Step 1 - Square Block] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Square Block] Faces: {block.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Square Block] {'PASS' if abs(bb.xlen - sq_side) < 0.01 and abs(bb.ylen - sq_side) < 0.01 and abs(bb.zlen - sq_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # ---------------------------------------------------------------
        # Step 2: Cut a circular hole through the block (negative extrusion)
        #         Circle centered on top face, radius = hole_r
        # ---------------------------------------------------------------
        block_with_hole = (
            block
            .faces(">Z").workplane()
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = block_with_hole.val().BoundingBox()
        vol2 = block_with_hole.val().Volume()
        hole_vol = math.pi * hole_r**2 * sq_height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = block_with_hole.faces("%Cylinder").size()
        print(f"[Step 2 - Hole Cut] BBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hole Cut] Volume: {vol2:.2f}, Expected ~{expected_vol2:.2f}")
        print(f"[Step 2 - Hole Cut] Cylindrical faces: {cyl_faces} (expected 1 for the hole)")
        print(f"[Step 2 - Hole Cut] {'PASS' if cyl_faces >= 1 else 'MISMATCH: no cylindrical face found'}")
    
        # ---------------------------------------------------------------
        # Step 3: Sketch an annulus on the top face of the block
        #         Inner radius = hole_r, Outer radius = pipe_or
        #         Extrude upward by pipe_h
        #
        # Note: Two concentric circles in CadQuery create an annular profile.
        # The inner cylindrical wall of the pipe merges with the hole wall
        # (same radius), so we get 2 cylindrical faces total:
        #   1) merged hole + pipe inner wall
        #   2) pipe outer wall
        # ---------------------------------------------------------------
        result = (
            block_with_hole
            .faces(">Z").workplane()
            .circle(pipe_or)          # outer circle of annulus
            .circle(hole_r)           # inner circle (creates annular region)
            .extrude(pipe_h)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # Expected volume = block_with_hole volume + annulus pipe volume
        annulus_vol = math.pi * (pipe_or**2 - hole_r**2) * pipe_h
        expected_vol3 = expected_vol2 + annulus_vol
        total_height = sq_height + pipe_h
        cyl_faces3 = result.faces("%Cylinder").size()
        planar_faces3 = result.faces("%Plane").size()
        print(f"[Step 3 - Pipe Annulus] BBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Pipe Annulus] Expected BBox z: {total_height:.2f}")
        print(f"[Step 3 - Pipe Annulus] Volume: {vol3:.2f}, Expected ~{expected_vol3:.2f}")
        print(f"[Step 3 - Pipe Annulus] Cylindrical faces: {cyl_faces3}")
        print(f"[Step 3 - Pipe Annulus]   - 1 merged inner wall (hole + pipe inner), 1 outer pipe wall = 2 total")
        print(f"[Step 3 - Pipe Annulus] Planar faces: {planar_faces3}")
        print(f"[Step 3 - Pipe Annulus] Total faces: {result.faces().size()}")
        print(f"[Step 3 - Pipe Annulus] Z height {'PASS' if abs(bb3.zlen - total_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 3 - Pipe Annulus] Volume {'PASS' if abs(vol3 - expected_vol3) < 1.0 else 'MISMATCH'}")
    
        # ---------------------------------------------------------------
        # Final object verification
        # ---------------------------------------------------------------
        TOL_DIM = 0.01   # dimensional tolerance (mm)
        TOL_VOL = 0.01   # volume tolerance (relative, 1%)
    
        bb_final = result.val().BoundingBox()
    
        # --- Bounding box ---
        assert abs(bb_final.xlen - sq_side) < TOL_DIM, \
            f"X dimension: expected {sq_side}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - sq_side) < TOL_DIM, \
            f"Y dimension: expected {sq_side}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - (sq_height + pipe_h)) < TOL_DIM, \
            f"Z dimension: expected {sq_height + pipe_h}, got {bb_final.zlen:.4f}"
    
        # --- Volume ---
        block_vol_solid = sq_side * sq_side * sq_height
        hole_volume     = math.pi * hole_r**2 * sq_height
        pipe_volume     = math.pi * (pipe_or**2 - hole_r**2) * pipe_h
        expected_total  = block_vol_solid - hole_volume + pipe_volume
        actual_vol      = result.val().Volume()
        assert abs(actual_vol - expected_total) / expected_total < TOL_VOL, \
            f"Volume: expected ~{expected_total:.2f}, got {actual_vol:.2f}"
    
        # --- Cylindrical faces ---
        # 2 cylindrical faces:
        #   1) merged inner wall (hole through block + pipe inner wall, same radius)
        #   2) pipe outer wall
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 2, \
            f"Cylindrical faces: expected 2 (merged inner + outer pipe), got {cyl_count}"
    
        # --- Hole is empty: center of block at mid-height should NOT be inside solid ---
        center_point = (0.0, 0.0, sq_height / 2.0)
        is_inside_hole = result.val().isInside(center_point)
        assert not is_inside_hole, \
            f"Center of hole at {center_point} should be empty, but isInside={is_inside_hole}"
    
        # --- Pipe wall is solid: point in annular region above block ---
        # radius = (hole_r + pipe_or) / 2 = 9mm, well within [8, 10]
        mid_r = (hole_r + pipe_or) / 2.0
        pipe_wall_point = (mid_r, 0.0, sq_height + pipe_h / 2.0)
        is_pipe_solid = result.val().isInside(pipe_wall_point)
        assert is_pipe_solid, \
            f"Pipe wall point {pipe_wall_point} should be inside solid, got isInside={is_pipe_solid}"
    
        # --- Block corner is solid ---
        corner_point = (sq_side / 2.0 - 1.0, sq_side / 2.0 - 1.0, sq_height / 2.0)
        is_corner_solid = result.val().isInside(corner_point)
        assert is_corner_solid, \
            f"Block corner {corner_point} should be inside solid, got isInside={is_corner_solid}"
    
        # --- Pipe interior (above block, inside inner radius) should be empty ---
        pipe_interior_point = (0.0, 0.0, sq_height + pipe_h / 2.0)
        is_pipe_interior_empty = result.val().isInside(pipe_interior_point)
        assert not is_pipe_interior_empty, \
            f"Pipe interior at {pipe_interior_point} should be empty, got isInside={is_pipe_interior_empty}"
    
        # --- Block region outside pipe but inside block boundary should be solid ---
        block_solid_point = (sq_side / 2.0 - 2.0, 0.0, sq_height / 2.0)
        is_block_solid = result.val().isInside(block_solid_point)
        assert is_block_solid, \
            f"Block solid region at {block_solid_point} should be inside solid, got isInside={is_block_solid}"
    
        print("\n[Final Verification] All assertions PASSED.")
        print(f"  BBox: {bb_final.xlen:.2f} x {bb_final.ylen:.2f} x {bb_final.zlen:.2f}")
        print(f"  Volume: {actual_vol:.2f} (expected ~{expected_total:.2f})")
        print(f"  Cylindrical faces: {cyl_count}")
        print(f"  Hole is empty: {not is_inside_hole}")
        print(f"  Pipe wall is solid: {is_pipe_solid}")
        print(f"  Pipe interior is empty: {not is_pipe_interior_empty}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681399/gpt_generated.stl')
