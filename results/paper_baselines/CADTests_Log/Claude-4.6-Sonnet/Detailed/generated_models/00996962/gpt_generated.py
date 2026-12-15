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
        plate_length = 1.5          # X dimension
        plate_width  = 1.37143      # Y dimension (~2/3 * 1.5 ≈ 1.0, but given as 1.37143)
        plate_height = 0.078171     # Z dimension
    
        groove_length = 0.085714    # X dimension of groove
        groove_height = plate_height  # Z spans full plate height
        # groove starts 0.685714 from left edge
        groove_start_from_left = 0.685714
    
        # Plate is centered at origin, so left edge is at X = -plate_length/2
        plate_left_x = -plate_length / 2.0   # = -0.75
        groove_start_x = plate_left_x + groove_start_from_left  # = -0.75 + 0.685714 = -0.064286
        groove_end_x   = groove_start_x + groove_length          # = -0.064286 + 0.085714 = 0.021428
        groove_center_x = (groove_start_x + groove_end_x) / 2.0  # = -0.021429
    
        print(f"[Params] plate_left_x = {plate_left_x:.6f}")
        print(f"[Params] groove_start_x = {groove_start_x:.6f}")
        print(f"[Params] groove_end_x   = {groove_end_x:.6f}")
        print(f"[Params] groove_center_x = {groove_center_x:.6f}")
    
        # --- Step 1: Create the base rectangular plate ---
        # Box centered at origin: X in [-0.75, 0.75], Y in [-0.685715, 0.685715], Z in [-0.039086, 0.039086]
        result = cq.Workplane("XY").box(plate_length, plate_width, plate_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_length * plate_width * plate_height
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base plate] Expected:    x={plate_length:.6f}, y={plate_width:.6f}, z={plate_height:.6f}")
        print(f"[Step 1 - Base plate] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - plate_length) < 0.001 and abs(bb.ylen - plate_width) < 0.001 and abs(bb.zlen - plate_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the slotted groove ---
        # The groove is a box: groove_length (X) × plate_width (Y, full depth) × plate_height (Z, full height)
        # centered at (groove_center_x, 0, 0)
        # We subtract it from the plate using .cut()
    
        groove = (
            cq.Workplane("XY")
            .center(groove_center_x, 0)
            .box(groove_length, plate_width, plate_height)
        )
    
        # --- Debug: Step 2 (groove before cut) ---
        bb_g = groove.val().BoundingBox()
        print(f"[Step 2 - Groove box] BoundingBox: xmin={bb_g.xmin:.6f}, xmax={bb_g.xmax:.6f}")
        print(f"[Step 2 - Groove box] xlen={bb_g.xlen:.6f} (expected: {groove_length:.6f})")
        print(f"[Step 2 - Groove box] ylen={bb_g.ylen:.6f} (expected: {plate_width:.6f})")
        print(f"[Step 2 - Groove box] zlen={bb_g.zlen:.6f} (expected: {plate_height:.6f})")
        print(f"[Step 2 - Groove box] {'PASS' if abs(bb_g.xlen - groove_length) < 0.001 else 'MISMATCH: groove X wrong'}")
    
        # --- Step 3: Subtract groove from plate ---
        result = result.cut(groove)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol_after = result.val().Volume()
        groove_vol = groove_length * plate_width * plate_height
        expected_vol_after = expected_vol - groove_vol
        print(f"[Step 3 - After cut] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - After cut] Volume: {vol_after:.6f} (expected: {expected_vol_after:.6f})")
        print(f"[Step 3 - After cut] Faces: {result.faces().size()}")
        # The groove cuts through full Y and full Z, so it creates a slot open on front and back faces
        # Expected faces: original 6 faces, groove removes parts of top/bottom/front/back and adds 2 side walls
        # Net: 6 - 4 partial + 2 new side walls + modified top/bottom = complex, just check volume
        vol_diff_pct = abs(vol_after - expected_vol_after) / expected_vol_after * 100
        print(f"[Step 3 - After cut] Volume diff: {vol_diff_pct:.4f}% (expected < 1%)")
        print(f"[Step 3 - After cut] {'PASS' if vol_diff_pct < 1.0 else 'MISMATCH: volume wrong after cut'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Overall bounding box should still match the plate (groove doesn't change outer bounds)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - plate_length) < TOL, \
            f"Final X: expected {plate_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - plate_width) < TOL, \
            f"Final Y: expected {plate_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - plate_height) < TOL, \
            f"Final Z: expected {plate_height}, got {bb_final.zlen}"
    
        # Volume check: plate minus groove
        final_vol = result.val().Volume()
        groove_vol = groove_length * plate_width * plate_height
        expected_final_vol = plate_length * plate_width * plate_height - groove_vol
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.6f}, got {final_vol:.6f}"
    
        # Groove position: check that a point inside the groove is NOT inside the solid
        # Groove center is at (groove_center_x, 0, 0)
        groove_interior_point = (groove_center_x, 0.0, 0.0)
        solid_shape = result.val()
        is_inside = solid_shape.isInside(groove_interior_point)
        assert not is_inside, \
            f"Groove interior point {groove_interior_point} should be OUTSIDE the solid (groove cut), but isInside={is_inside}"
    
        # Check that a point clearly inside the plate (away from groove) IS inside the solid
        plate_interior_point = (-0.5, 0.0, 0.0)  # well within plate, away from groove
        is_plate_inside = solid_shape.isInside(plate_interior_point)
        assert is_plate_inside, \
            f"Plate interior point {plate_interior_point} should be INSIDE the solid, but isInside={is_plate_inside}"
    
        # Check groove X bounds
        # The groove should create faces at groove_start_x and groove_end_x
        # Verify by checking faces count > 6 (groove adds internal faces)
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count should be > 6 after groove cut, got {face_count}"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] Plate: {plate_length} x {plate_width} x {plate_height}")
        print(f"[Final] Groove: {groove_length} x {plate_width} x {plate_height} at X center={groove_center_x:.6f}")
        print(f"[Final] Volume: {final_vol:.6f}")
        print(f"[Final] Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00996962/gpt_generated.stl')
