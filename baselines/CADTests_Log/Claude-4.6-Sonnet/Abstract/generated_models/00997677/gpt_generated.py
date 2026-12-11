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
        slab_length = 80.0   # X
        slab_width  = 40.0   # Y
        slab_height = 5.0    # Z (small extrusion)
    
        col_length  = 15.0   # X dimension of each column
        col_width   = 30.0   # Y dimension of each column
        col_height  = 40.0   # Z height of columns (protruding upward)
    
        # X offset: place columns near each end of the slab
        # Slab goes from -40 to +40 in X; columns centered at ±(40 - 7.5) = ±32.5
        col_x_offset = (slab_length / 2) - (col_length / 2)   # = 32.5
        col_y_offset = 0.0  # centered in Y
    
        # --- Step 1: Base slab ---
        result = cq.Workplane("XY").box(slab_length, slab_width, slab_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = slab_length * slab_width * slab_height
        print(f"[Step 1 - Base slab] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base slab] Expected:    x={slab_length:.2f}, y={slab_width:.2f}, z={slab_height:.2f}")
        print(f"[Step 1 - Base slab] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base slab] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base slab] {'PASS' if abs(bb.xlen - slab_length) < 0.01 and abs(bb.ylen - slab_width) < 0.01 and abs(bb.zlen - slab_height) < 0.01 else 'MISMATCH: slab dimensions wrong'}")
    
        # --- Step 2: First column (positive X end) ---
        # The slab top face is at Z = slab_height/2 = 2.5
        # Columns are extruded upward from the top face
        # Column center in Z: slab_height/2 + col_height/2
        col1 = (
            cq.Workplane("XY")
            .workplane(offset=slab_height / 2)   # start at top of slab
            .center(col_x_offset, col_y_offset)
            .rect(col_length, col_width)
            .extrude(col_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = col1.val().BoundingBox()
        vol2 = col1.val().Volume()
        expected_vol2 = col_length * col_width * col_height
        print(f"[Step 2 - Column 1] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Column 1] Expected:    x={col_length:.2f}, y={col_width:.2f}, z={col_height:.2f}")
        print(f"[Step 2 - Column 1] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Column 1] Faces: {col1.faces().size()} (expected: 6 for a box)")
        print(f"[Step 2 - Column 1] {'PASS' if abs(bb2.xlen - col_length) < 0.01 and abs(bb2.ylen - col_width) < 0.01 and abs(bb2.zlen - col_height) < 0.01 else 'MISMATCH: column 1 dimensions wrong'}")
    
        # --- Step 3: Second column (negative X end) ---
        col2 = (
            cq.Workplane("XY")
            .workplane(offset=slab_height / 2)
            .center(-col_x_offset, col_y_offset)
            .rect(col_length, col_width)
            .extrude(col_height)
        )
    
        # --- Debug: Step 3 ---
        bb3 = col2.val().BoundingBox()
        vol3 = col2.val().Volume()
        print(f"[Step 3 - Column 2] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Column 2] Expected:    x={col_length:.2f}, y={col_width:.2f}, z={col_height:.2f}")
        print(f"[Step 3 - Column 2] Volume: {vol3:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 3 - Column 2] Faces: {col2.faces().size()} (expected: 6 for a box)")
        print(f"[Step 3 - Column 2] {'PASS' if abs(bb3.xlen - col_length) < 0.01 and abs(bb3.ylen - col_width) < 0.01 and abs(bb3.zlen - col_height) < 0.01 else 'MISMATCH: column 2 dimensions wrong'}")
    
        # --- Step 4: Union all parts ---
        result = result.union(col1).union(col2)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_total_vol = (slab_length * slab_width * slab_height) + 2 * (col_length * col_width * col_height)
        print(f"[Step 4 - Union] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union] Expected BB: x={slab_length:.2f}, y={slab_width:.2f}, z={slab_height + col_height:.2f}")
        print(f"[Step 4 - Union] Volume: {vol4:.2f} (expected: {expected_total_vol:.2f})")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        # Bounding box check
        bb_x_ok = abs(bb4.xlen - slab_length) < 0.1
        bb_y_ok = abs(bb4.ylen - slab_width) < 0.1
        bb_z_ok = abs(bb4.zlen - (slab_height + col_height)) < 0.1
        print(f"[Step 4 - Union] BB X: {'PASS' if bb_x_ok else 'MISMATCH'}")
        print(f"[Step 4 - Union] BB Y: {'PASS' if bb_y_ok else 'MISMATCH'}")
        print(f"[Step 4 - Union] BB Z: {'PASS' if bb_z_ok else 'MISMATCH'}")
        vol_ok = abs(vol4 - expected_total_vol) / expected_total_vol < 0.01
        print(f"[Step 4 - Union] Volume: {'PASS' if vol_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box
        final_bb = result.val().BoundingBox()
        assert abs(final_bb.xlen - slab_length) < TOL, \
            f"Final X: expected {slab_length}, got {final_bb.xlen}"
        assert abs(final_bb.ylen - slab_width) < TOL, \
            f"Final Y: expected {slab_width}, got {final_bb.ylen}"
        assert abs(final_bb.zlen - (slab_height + col_height)) < TOL, \
            f"Final Z: expected {slab_height + col_height}, got {final_bb.zlen}"
    
        # Volume: slab + 2 columns (no overlap since columns sit on top)
        expected_vol_final = (slab_length * slab_width * slab_height) + 2 * (col_length * col_width * col_height)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected {expected_vol_final:.2f}, got {actual_vol:.2f}"
    
        # The slab bottom should be at Z = -slab_height/2
        assert abs(final_bb.zmin - (-slab_height / 2)) < TOL, \
            f"Slab bottom Z: expected {-slab_height/2}, got {final_bb.zmin}"
    
        # The top of columns should be at Z = slab_height/2 + col_height
        expected_zmax = slab_height / 2 + col_height
        assert abs(final_bb.zmax - expected_zmax) < TOL, \
            f"Column top Z: expected {expected_zmax}, got {final_bb.zmax}"
    
        # Symmetry: center of bounding box should be at X=0, Y=0
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y}"
    
        # Check that a point inside the slab is inside the solid
        slab_interior = (0, 0, 0)
        assert result.val().isInside(slab_interior), \
            f"Point {slab_interior} should be inside the slab"
    
        # Check that a point inside column 1 is inside the solid
        col1_interior = (col_x_offset, 0, slab_height / 2 + col_height / 2)
        assert result.val().isInside(col1_interior), \
            f"Point {col1_interior} should be inside column 1"
    
        # Check that a point inside column 2 is inside the solid
        col2_interior = (-col_x_offset, 0, slab_height / 2 + col_height / 2)
        assert result.val().isInside(col2_interior), \
            f"Point {col2_interior} should be inside column 2"
    
        # Check that a point between the columns (above slab, not in a column) is NOT inside
        gap_point = (0, 0, slab_height / 2 + col_height / 2)
        assert not result.val().isInside(gap_point), \
            f"Point {gap_point} should NOT be inside (gap between columns)"
    
        # Face count: union of 3 boxes sharing faces
        # Slab: 6 faces; each column: 6 faces; but shared/merged faces reduce count
        # After union: slab top has 2 rectangular holes where columns attach → 3 planar regions on top
        # Rough check: should have more than 6 faces
        face_count = result.faces().size()
        assert face_count > 6, f"Face count should be > 6 for union of 3 boxes, got {face_count}"
        print(f"[Final] All assertions passed. Face count: {face_count}, Volume: {actual_vol:.2f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997677/gpt_generated.stl')
