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
        plate_len    = 0.03547    # X
        plate_width  = 1.27689    # Y
        plate_height = 0.14188    # Z
    
        hole_len     = 0.03547    # X (same as plate — spans full X width)
        hole_width   = 0.5677508  # Y
        hole_depth   = 0.094585   # Z
    
        padding      = 0.047292   # gap between holes and edges
    
        # Small epsilon to avoid coincident-face boolean failures in X
        eps = 1e-4
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").box(plate_len, plate_width, plate_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base plate] Expected:    x={plate_len:.6f}, y={plate_width:.6f}, z={plate_height:.6f}")
        vol_base = result.val().Volume()
        expected_vol = plate_len * plate_width * plate_height
        print(f"[Step 1 - Base plate] Volume: {vol_base:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6)")
        pass1 = (abs(bb.xlen - plate_len) < 1e-4 and abs(bb.ylen - plate_width) < 1e-4 and abs(bb.zlen - plate_height) < 1e-4)
        print(f"[Step 1 - Base plate] {'PASS' if pass1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Compute hole positions ---
        # Plate centered at origin: Y from -plate_width/2 to +plate_width/2
        # Left hole center Y:  -plate_width/2 + padding + hole_width/2
        # Right hole center Y: +plate_width/2 - padding - hole_width/2
        left_hole_cy  = -plate_width/2 + padding + hole_width/2
        right_hole_cy = +plate_width/2 - padding - hole_width/2
    
        print(f"\n[Step 2 - Hole positions]")
        print(f"  Left hole center Y:  {left_hole_cy:.7f}")
        print(f"  Right hole center Y: {right_hole_cy:.7f}")
        print(f"  Gap between holes:   {right_hole_cy - left_hole_cy - hole_width:.7f} (expected ~{padding:.7f})")
        print(f"  Left edge gap:       {left_hole_cy - hole_width/2 + plate_width/2:.7f} (expected ~{padding:.7f})")
        print(f"  Right edge gap:      {plate_width/2 - right_hole_cy - hole_width/2:.7f} (expected ~{padding:.7f})")
    
        # --- Step 3: Cut left hole using a cutter solid ---
        # Since hole_len == plate_len, use eps-enlarged cutter to avoid coincident face issues
        # Build cutter box for left hole, positioned correctly
        # Hole is cut from top face downward by hole_depth
        # Top face is at Z = plate_height/2
        # Hole bottom is at Z = plate_height/2 - hole_depth
        # Hole center Z = plate_height/2 - hole_depth/2
    
        hole_cz = plate_height/2 - hole_depth/2  # center Z of hole cutter
    
        left_cutter = (
            cq.Workplane("XY")
            .box(hole_len + eps, hole_width, hole_depth)
            .translate((0, left_hole_cy, hole_cz))
        )
    
        # --- Debug: Step 3 cutter ---
        bb_c = left_cutter.val().BoundingBox()
        print(f"\n[Step 3 - Left cutter] BBox: x={bb_c.xlen:.6f}, y={bb_c.ylen:.6f}, z={bb_c.zlen:.6f}")
        print(f"[Step 3 - Left cutter] Center: y={( bb_c.ymin+bb_c.ymax)/2:.7f}, z={(bb_c.zmin+bb_c.zmax)/2:.7f}")
        print(f"[Step 3 - Left cutter] Expected center y={left_hole_cy:.7f}, z={hole_cz:.7f}")
    
        result = result.cut(left_cutter)
    
        # --- Debug: Step 3 after cut ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        vol_after_left = expected_vol - hole_len * hole_width * hole_depth
        print(f"[Step 3 - Left hole cut] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Left hole cut] Volume: {vol:.8f} (expected ~{vol_after_left:.8f})")
        print(f"[Step 3 - Left hole cut] Faces: {result.faces().size()}")
        pass3 = abs(vol - vol_after_left) < 1e-5
        print(f"[Step 3 - Left hole cut] {'PASS' if pass3 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Cut right hole ---
        right_cutter = (
            cq.Workplane("XY")
            .box(hole_len + eps, hole_width, hole_depth)
            .translate((0, right_hole_cy, hole_cz))
        )
    
        # --- Debug: Step 4 cutter ---
        bb_c = right_cutter.val().BoundingBox()
        print(f"\n[Step 4 - Right cutter] BBox: x={bb_c.xlen:.6f}, y={bb_c.ylen:.6f}, z={bb_c.zlen:.6f}")
        print(f"[Step 4 - Right cutter] Center: y={(bb_c.ymin+bb_c.ymax)/2:.7f}, z={(bb_c.zmin+bb_c.zmax)/2:.7f}")
        print(f"[Step 4 - Right cutter] Expected center y={right_hole_cy:.7f}, z={hole_cz:.7f}")
    
        result = result.cut(right_cutter)
    
        # --- Debug: Step 4 after cut ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        vol_after_both = expected_vol - 2 * hole_len * hole_width * hole_depth
        print(f"[Step 4 - Right hole cut] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 4 - Right hole cut] Volume: {vol:.8f} (expected ~{vol_after_both:.8f})")
        print(f"[Step 4 - Right hole cut] Faces: {result.faces().size()}")
        pass4 = abs(vol - vol_after_both) < 1e-5
        print(f"[Step 4 - Right hole cut] {'PASS' if pass4 else 'MISMATCH: volume wrong'}")
    
        # --- Step 5: Translate ---
        # Offset 0.111555 in Y, centered in Z (already centered at Z=0)
        ty = 0.111555
        tz = 0.0  # already centered in Z
    
        result = result.translate((0, ty, tz))
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cy_center = (bb.ymin + bb.ymax) / 2
        cz_center = (bb.zmin + bb.zmax) / 2
        print(f"\n[Step 5 - Translate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 5 - Translate] BBox center Y: {cy_center:.7f} (expected ~{ty:.7f})")
        print(f"[Step 5 - Translate] BBox center Z: {cz_center:.7f} (expected ~0.0)")
        print(f"[Step 5 - Translate] Volume: {vol:.8f} (expected ~{vol_after_both:.8f})")
        pass5 = (abs(cy_center - ty) < 1e-4 and abs(cz_center) < 1e-4)
        print(f"[Step 5 - Translate] {'PASS' if pass5 else 'MISMATCH: translation wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions should match original plate
        assert abs(bb.xlen - plate_len) < TOL, \
            f"X dim: expected {plate_len}, got {bb.xlen}"
        assert abs(bb.ylen - plate_width) < TOL, \
            f"Y dim: expected {plate_width}, got {bb.ylen}"
        assert abs(bb.zlen - plate_height) < TOL, \
            f"Z dim: expected {plate_height}, got {bb.zlen}"
    
        # Center in Y should be at ty
        cy = (bb.ymin + bb.ymax) / 2
        assert abs(cy - ty) < TOL, \
            f"Y center: expected {ty}, got {cy}"
    
        # Center in Z should be ~0
        cz = (bb.zmin + bb.zmax) / 2
        assert abs(cz) < TOL, \
            f"Z center: expected 0.0, got {cz}"
    
        # Volume check: two rectangular pockets removed
        expected_final_vol = plate_len * plate_width * plate_height - 2 * hole_len * hole_width * hole_depth
        actual_vol = result.val().Volume()
        rel_err = abs(actual_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.02, \
            f"Volume: expected ~{expected_final_vol:.8f}, got {actual_vol:.8f}, rel_err={rel_err:.4f}"
    
        # Face count should be more than 6 (pockets add faces)
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count should be > 6 (has pockets), got {face_count}"
    
        # Verify holes are present: check that points inside hole regions are NOT inside the solid
        # Left hole center (before translation was at y=left_hole_cy, z=hole_cz)
        # After translation, y shifts by ty
        left_hole_test_pt = (0, left_hole_cy + ty, hole_cz)
        right_hole_test_pt = (0, right_hole_cy + ty, hole_cz)
        solid = result.val()
        assert not solid.isInside(left_hole_test_pt, 1e-5), \
            f"Left hole center should be outside solid (hole not cut properly)"
        assert not solid.isInside(right_hole_test_pt, 1e-5), \
            f"Right hole center should be outside solid (hole not cut properly)"
    
        # Verify plate body is present: a point in the remaining solid (bottom of plate)
        bottom_pt = (0, ty, -plate_height/2 + 0.01)
        assert solid.isInside(bottom_pt, 1e-5), \
            f"Bottom of plate should be inside solid"
    
        print(f"\n[Final verification] All assertions passed!")
        print(f"  BBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"  Center Y: {cy:.7f}, Center Z: {cz:.7f}")
        print(f"  Volume: {actual_vol:.8f} (expected ~{expected_final_vol:.8f})")
        print(f"  Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00521437/gpt_generated.stl')
