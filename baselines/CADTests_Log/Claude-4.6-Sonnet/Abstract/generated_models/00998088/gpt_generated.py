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
        plate_length = 80.0   # X direction (long)
        plate_width  = 30.0   # Y direction (short)
        plate_height = 5.0    # Z direction (extrusion)
        sq_size      = 10.0   # square cutout side length
        fillet_r     = 2.0    # rounded corner radius on cutouts
    
        # Cutout centers on the +Y long edge:
        # Plate corners at (±40, ±15). Cutout squares are 10x10,
        # placed so their outer corner aligns with the plate corner.
        # Cutout center = (±35, +10)
        cx1 =  (plate_length / 2 - sq_size / 2)   # +35
        cy1 =  (plate_width  / 2 - sq_size / 2)   # +10
        cx2 = -(plate_length / 2 - sq_size / 2)   # -35
        cy2 =  (plate_width  / 2 - sq_size / 2)   # +10
    
        # --- Step 1: Base rectangular plate ---
        result = cq.Workplane("XY").rect(plate_length, plate_width).extrude(plate_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_length * plate_width * plate_height
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base plate] Expected: {plate_length} x {plate_width} x {plate_height}")
        print(f"[Step 1 - Base plate] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - plate_length) < 0.01 and abs(bb.ylen - plate_width) < 0.01 and abs(bb.zlen - plate_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Build first rounded-square cutout solid at (cx1, cy1) ---
        # Create a standalone rounded-square prism, then subtract from plate
        cutout1 = (
            cq.Workplane("XY", origin=(cx1, cy1, 0))
            .rect(sq_size, sq_size)
            .extrude(plate_height)
            .edges("|Z")
            .fillet(fillet_r)
        )
    
        # --- Debug: Step 2 ---
        bb_c1 = cutout1.val().BoundingBox()
        vol_c1 = cutout1.val().Volume()
        rounded_sq_area = sq_size * sq_size - (4 - math.pi) * fillet_r ** 2
        expected_vol_c1 = rounded_sq_area * plate_height
        print(f"[Step 2 - Cutout1 solid] BoundingBox: x={bb_c1.xlen:.2f}, y={bb_c1.ylen:.2f}, z={bb_c1.zlen:.2f}")
        print(f"[Step 2 - Cutout1 solid] Center: xmin={bb_c1.xmin:.2f}, xmax={bb_c1.xmax:.2f}, ymin={bb_c1.ymin:.2f}, ymax={bb_c1.ymax:.2f}")
        print(f"[Step 2 - Cutout1 solid] Volume: {vol_c1:.4f} (expected ~{expected_vol_c1:.4f})")
        print(f"[Step 2 - Cutout1 solid] Faces: {cutout1.faces().size()}")
        print(f"[Step 2 - Cutout1 solid] Positioned at cx1={cx1}: {'PASS' if abs((bb_c1.xmin + bb_c1.xmax)/2 - cx1) < 0.1 else 'MISMATCH'}")
    
        # --- Step 3: Build second rounded-square cutout solid at (cx2, cy2) ---
        cutout2 = (
            cq.Workplane("XY", origin=(cx2, cy2, 0))
            .rect(sq_size, sq_size)
            .extrude(plate_height)
            .edges("|Z")
            .fillet(fillet_r)
        )
    
        # --- Debug: Step 3 ---
        bb_c2 = cutout2.val().BoundingBox()
        vol_c2 = cutout2.val().Volume()
        print(f"[Step 3 - Cutout2 solid] BoundingBox: x={bb_c2.xlen:.2f}, y={bb_c2.ylen:.2f}, z={bb_c2.zlen:.2f}")
        print(f"[Step 3 - Cutout2 solid] Center: xmin={bb_c2.xmin:.2f}, xmax={bb_c2.xmax:.2f}, ymin={bb_c2.ymin:.2f}, ymax={bb_c2.ymax:.2f}")
        print(f"[Step 3 - Cutout2 solid] Volume: {vol_c2:.4f} (expected ~{expected_vol_c1:.4f})")
        print(f"[Step 3 - Cutout2 solid] Faces: {cutout2.faces().size()}")
        print(f"[Step 3 - Cutout2 solid] Positioned at cx2={cx2}: {'PASS' if abs((bb_c2.xmin + bb_c2.xmax)/2 - cx2) < 0.1 else 'MISMATCH'}")
    
        # --- Step 4: Subtract both cutouts from the base plate ---
        result = result.cut(cutout1).cut(cutout2)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_vol4 = expected_vol - 2 * rounded_sq_area * plate_height
        print(f"[Step 4 - After cuts] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - After cuts] Volume: {vol4:.4f} (expected ~{expected_vol4:.4f})")
        print(f"[Step 4 - After cuts] Faces: {result.faces().size()}")
        print(f"[Step 4 - After cuts] Bounding box unchanged: {'PASS' if abs(bb4.xlen - plate_length) < 0.01 and abs(bb4.ylen - plate_width) < 0.01 and abs(bb4.zlen - plate_height) < 0.01 else 'MISMATCH'}")
        vol_diff_pct = abs(vol4 - expected_vol4) / expected_vol4 * 100
        print(f"[Step 4 - After cuts] Volume diff: {vol_diff_pct:.2f}% {'PASS' if vol_diff_pct < 5 else 'MISMATCH'}")
    
        # --- Debug: verify cutout positions using isInside ---
        solid_shape = result.val()
        pt1_inside = solid_shape.isInside(cq.Vector(cx1, cy1, plate_height / 2))
        pt2_inside = solid_shape.isInside(cq.Vector(cx2, cy2, plate_height / 2))
        pt_center  = solid_shape.isInside(cq.Vector(0, 0, plate_height / 2))
        print(f"[Debug] Point at cutout1 center ({cx1},{cy1}) inside solid: {pt1_inside} (expected False)")
        print(f"[Debug] Point at cutout2 center ({cx2},{cy2}) inside solid: {pt2_inside} (expected False)")
        print(f"[Debug] Point at plate center (0,0) inside solid: {pt_center} (expected True)")
        print(f"[Debug] Cutout1 hollow: {'PASS' if not pt1_inside else 'MISMATCH'}")
        print(f"[Debug] Cutout2 hollow: {'PASS' if not pt2_inside else 'MISMATCH'}")
        print(f"[Debug] Plate center solid: {'PASS' if pt_center else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_final = result.val().BoundingBox()
    
        # 1. Overall bounding box must match the original plate
        assert abs(bb_final.xlen - plate_length) < TOL, \
            f"X length: expected {plate_length}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - plate_width) < TOL, \
            f"Y length: expected {plate_width}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - plate_height) < TOL, \
            f"Z height: expected {plate_height}, got {bb_final.zlen:.4f}"
    
        # 2. Volume must be less than the solid plate
        solid_vol = plate_length * plate_width * plate_height
        assert result.val().Volume() < solid_vol, \
            f"Volume should be less than solid plate {solid_vol:.2f}, got {result.val().Volume():.4f}"
    
        # 3. Volume must be approximately solid minus two rounded-square cutouts
        rounded_sq_area_check = sq_size * sq_size - (4 - math.pi) * fillet_r ** 2
        expected_final_vol = solid_vol - 2 * rounded_sq_area_check * plate_height
        actual_vol = result.val().Volume()
        vol_tol_pct = 0.05  # 5% tolerance
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < vol_tol_pct, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {actual_vol:.4f} (diff > 5%)"
    
        # 4. There should be more than 6 faces (cutouts add faces)
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count should be > 6 (cutouts add faces), got {face_count}"
    
        # 5. There should be cylindrical faces from the rounded corners of the cutouts
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, \
            f"Expected at least 2 cylindrical faces from rounded cutout corners, got {cyl_faces}"
    
        # 6. Cutout regions should be hollow
        assert not solid_shape.isInside(cq.Vector(cx1, cy1, plate_height / 2)), \
            f"Point ({cx1},{cy1},{plate_height/2}) should be inside cutout (not solid)"
        assert not solid_shape.isInside(cq.Vector(cx2, cy2, plate_height / 2)), \
            f"Point ({cx2},{cy2},{plate_height/2}) should be inside cutout (not solid)"
    
        # 7. Center of plate should be inside solid
        assert solid_shape.isInside(cq.Vector(0, 0, plate_height / 2)), \
            f"Center of plate (0,0,{plate_height/2}) should be inside solid"
    
        # 8. Face count should be >= 14 after two cutouts
        assert face_count >= 14, \
            f"Face count should be >= 14 after two cutouts, got {face_count}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998088/gpt_generated.stl')
