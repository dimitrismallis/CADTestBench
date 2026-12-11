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
        L = 0.75        # length (X)
        W = 0.28043     # width (Y)
        H = 0.02045     # height (Z)
    
        cut_L = 0.318403   # cut-out length (X)
        cut_W = 0.157741   # cut-out width (Y)
        cut_offset = 0.021963  # offset above midpoint of width
    
        # --- Step 1: Create base rectangular prism centered at origin ---
        base = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = L * W * H
        print(f"[Step 1 - Base prism] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base prism] Expected: {L} x {W} x {H}")
        print(f"[Step 1 - Base prism] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base prism] Faces: {base.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base prism] {'PASS' if abs(bb.xlen - L) < 0.001 and abs(bb.ylen - W) < 0.001 and abs(bb.zlen - H) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the cut-out ---
        # Cut-out is centered along length (X=0) and offset above midpoint of width
        # Y center of cut-out = 0 + cut_offset = 0.021963
        # The cut goes through the full height (thru-all)
        cut_x_center = 0.0
        cut_y_center = cut_offset  # 0.021963 above midpoint (which is at Y=0)
    
        result = (
            base
            .faces(">Z").workplane()
            .center(cut_x_center, cut_y_center)
            .rect(cut_L, cut_W)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cut_vol = cut_L * cut_W * H
        expected_vol2 = expected_vol - cut_vol
        print(f"\n[Step 2 - Cut-out] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Cut-out] Volume: {vol2:.6f} (expected: ~{expected_vol2:.6f})")
        print(f"[Step 2 - Cut-out] Faces: {result.faces().size()} (expected: 10 for box with rectangular hole)")
        print(f"[Step 2 - Cut-out] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 2 - Cut-out] {'PASS' if abs(vol2 - expected_vol2) < 0.0001 else 'MISMATCH: volume wrong'}")
    
        # Verify cut-out position by checking if a point inside the cut-out is NOT inside the solid
        # Point at cut center: (0, 0.021963, 0) should be outside (in the hole)
        test_point_in_hole = (cut_x_center, cut_y_center, 0.0)
        test_point_in_solid = (0.35, 0.0, 0.0)  # near edge, should be inside
        is_hole = result.val().isInside(test_point_in_hole)
        is_solid = result.val().isInside(test_point_in_solid)
        print(f"[Step 2 - Cut-out] Point at cut center {test_point_in_hole} isInside: {is_hole} (expected: False - it's a hole)")
        print(f"[Step 2 - Cut-out] Point in solid {test_point_in_solid} isInside: {is_solid} (expected: True)")
        print(f"[Step 2 - Cut-out] {'PASS' if not is_hole and is_solid else 'MISMATCH: hole position wrong'}")
    
        # --- Step 3: Rotate -90 degrees around X-axis ---
        # Rotation by -90° around X: Y -> Z, Z -> -Y
        # After rotation: the part that was in XY plane is now in XZ plane
        result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        print(f"\n[Step 3 - Rotate -90° X] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Rotate -90° X] Expected: x={L:.5f}, y={H:.5f}, z={W:.5f}")
        print(f"[Step 3 - Rotate -90° X] Volume: {vol3:.6f} (should be same as step 2: {vol2:.6f})")
        print(f"[Step 3 - Rotate -90° X] {'PASS' if abs(bb3.xlen - L) < 0.001 and abs(bb3.ylen - H) < 0.001 and abs(bb3.zlen - W) < 0.001 else 'MISMATCH: rotation dimensions wrong'}")
    
        # --- Step 4: Center and align in 3D space ---
        # After rotation, check the center and translate to origin if needed
        center = result.val().CenterOfBoundBox()
        print(f"\n[Step 4 - Center check] Center of bounding box: ({center.x:.5f}, {center.y:.5f}, {center.z:.5f})")
    
        # Translate to center at origin
        result = result.translate((-center.x, -center.y, -center.z))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        center4 = result.val().CenterOfBoundBox()
        vol4 = result.val().Volume()
        print(f"[Step 4 - Centered] BoundingBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Centered] Center: ({center4.x:.5f}, {center4.y:.5f}, {center4.z:.5f})")
        print(f"[Step 4 - Centered] Volume: {vol4:.6f}")
        print(f"[Step 4 - Centered] {'PASS' if abs(center4.x) < 0.001 and abs(center4.y) < 0.001 and abs(center4.z) < 0.001 else 'MISMATCH: not centered'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box after rotation and centering
        # X: length = 0.75, Y: height = 0.02045, Z: width = 0.28043
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - L) < TOL, f"Final X (length): expected {L}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - H) < TOL, f"Final Y (height after rotation): expected {H}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - W) < TOL, f"Final Z (width after rotation): expected {W}, got {bb_final.zlen}"
    
        # Volume check
        cut_vol = cut_L * cut_W * H
        expected_final_vol = L * W * H - cut_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.6f}, got {actual_vol:.6f}"
    
        # Center check - should be at origin
        final_center = result.val().CenterOfBoundBox()
        assert abs(final_center.x) < TOL, f"Center X: expected 0, got {final_center.x}"
        assert abs(final_center.y) < TOL, f"Center Y: expected 0, got {final_center.y}"
        assert abs(final_center.z) < TOL, f"Center Z: expected 0, got {final_center.z}"
    
        # Face count: box with rectangular through-hole = 10 faces
        face_count = result.faces().size()
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        # No cylindrical faces (rectangular cut-out)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # The cut-out should create a through-hole - verify with facesIntersectedByLine
        # After rotation, the cut-out is now in XZ plane, going through Y direction
        # A line through the cut center along Y should intersect 2 faces (entry and exit of hole walls)
        # Actually the hole goes through Y (was Z before rotation)
        # Cut center was at (0, 0.021963, 0) before rotation
        # After -90° X rotation: Y->Z, Z->-Y, so (0, 0.021963, 0) -> (0, 0, 0.021963)
        # After centering: need to account for translation
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] BoundingBox: {bb_final.xlen:.5f} x {bb_final.ylen:.5f} x {bb_final.zlen:.5f}")
        print(f"[Final Verification] Volume: {actual_vol:.6f}")
        print(f"[Final Verification] Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00002298/gpt_generated.stl')
