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
        side_length = 1.00328
        height = 0.271665
        rot_z = 22.4       # degrees around Z
        rot_x = -90.0      # degrees around X
        translate = (-0.176576, 0, 0.286546)
    
        # For a regular octagon with side length s:
        # circumradius R = s / (2 * sin(pi/n)) where n=8
        n = 8
        R = side_length / (2 * math.sin(math.pi / n))
        diameter = 2 * R
        print(f"[Params] side_length={side_length}, height={height}")
        print(f"[Params] circumradius R={R:.6f}, diameter={diameter:.6f}")
    
        # --- Step 1: Create regular octagon and extrude ---
        result = cq.Workplane("XY").polygon(n, diameter).extrude(height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Theoretical area of regular octagon: 2*(1+sqrt(2))*s^2
        oct_area = 2 * (1 + math.sqrt(2)) * side_length**2
        expected_vol = oct_area * height
        face_count = result.faces().size()
        print(f"[Step 1 - Octagon Extrude] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Octagon Extrude] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Octagon Extrude] Face count: {face_count} (expected 10 for octagonal prism)")
        print(f"[Step 1 - Octagon Extrude] Z extent: {bb.zlen:.5f} (expected {height:.5f})")
        print(f"[Step 1 - Octagon Extrude] {'PASS' if abs(bb.zlen - height) < 0.001 and abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Rotate 22.4 degrees around Z-axis ---
        # Use rotate: axis from (0,0,0) to (0,0,1), angle=22.4
        result = result.rotate((0, 0, 0), (0, 0, 1), rot_z)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        print(f"[Step 2 - Rotate Z {rot_z}°] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Rotate Z {rot_z}°] Volume: {vol2:.6f} (should be unchanged: {expected_vol:.6f})")
        print(f"[Step 2 - Rotate Z {rot_z}°] Z extent unchanged: {abs(bb2.zlen - height) < 0.001}")
        print(f"[Step 2 - Rotate Z {rot_z}°] {'PASS' if abs(vol2 - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Rotate -90 degrees around X-axis ---
        # After this rotation, the extrusion axis (Z) becomes Y-axis
        result = result.rotate((0, 0, 0), (1, 0, 0), rot_x)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        print(f"[Step 3 - Rotate X {rot_x}°] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Rotate X {rot_x}°] Volume: {vol3:.6f} (should be unchanged: {expected_vol:.6f})")
        # After -90° X rotation: Z->Y, Y->Z, so height should now be in Y
        print(f"[Step 3 - Rotate X {rot_x}°] Y extent (was Z height): {bb3.ylen:.5f} (expected ~{height:.5f})")
        print(f"[Step 3 - Rotate X {rot_x}°] {'PASS' if abs(vol3 - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Translate to (-0.176576, 0, 0.286546) ---
        result = result.translate(translate)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        center = result.val().CenterOfBoundBox()
        print(f"[Step 4 - Translate] BoundingBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Translate] Volume: {vol4:.6f} (should be unchanged: {expected_vol:.6f})")
        print(f"[Step 4 - Translate] BBox center: ({center.x:.5f}, {center.y:.5f}, {center.z:.5f})")
        # The bounding box center should be shifted by translate from the pre-translate center
        pre_center_x = (bb3.xmin + bb3.xmax) / 2
        pre_center_y = (bb3.ymin + bb3.ymax) / 2
        pre_center_z = (bb3.zmin + bb3.zmax) / 2
        expected_cx = pre_center_x + translate[0]
        expected_cy = pre_center_y + translate[1]
        expected_cz = pre_center_z + translate[2]
        print(f"[Step 4 - Translate] Expected center: ({expected_cx:.5f}, {expected_cy:.5f}, {expected_cz:.5f})")
        print(f"[Step 4 - Translate] {'PASS' if abs(vol4 - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        final_vol = result.val().Volume()
        oct_area = 2 * (1 + math.sqrt(2)) * side_length**2
        expected_vol_final = oct_area * height
    
        # Volume should be preserved through all rigid body transforms
        assert abs(final_vol - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {final_vol:.6f}"
    
        # Face count: octagonal prism has 10 faces (2 octagons + 8 rectangles)
        fc = result.faces().size()
        assert fc == 10, f"Face count: expected 10, got {fc}"
    
        # Bounding box dimensions should be preserved (same as after step 3, just shifted)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - bb3.xlen) < TOL, \
            f"X extent changed after translate: expected {bb3.xlen:.5f}, got {bb_final.xlen:.5f}"
        assert abs(bb_final.ylen - bb3.ylen) < TOL, \
            f"Y extent changed after translate: expected {bb3.ylen:.5f}, got {bb_final.ylen:.5f}"
        assert abs(bb_final.zlen - bb3.zlen) < TOL, \
            f"Z extent changed after translate: expected {bb3.zlen:.5f}, got {bb_final.zlen:.5f}"
    
        # After -90° X rotation, the height (originally Z) should now be in Y
        assert abs(bb_final.ylen - height) < TOL, \
            f"Y extent (height after X rotation): expected {height:.5f}, got {bb_final.ylen:.5f}"
    
        # Center of bounding box should match expected translated position
        final_center = result.val().CenterOfBoundBox()
        assert abs(final_center.x - expected_cx) < TOL, \
            f"Center X: expected {expected_cx:.5f}, got {final_center.x:.5f}"
        assert abs(final_center.y - expected_cy) < TOL, \
            f"Center Y: expected {expected_cy:.5f}, got {final_center.y:.5f}"
        assert abs(final_center.z - expected_cz) < TOL, \
            f"Center Z: expected {expected_cz:.5f}, got {final_center.z:.5f}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] Volume: {final_vol:.6f}")
        print(f"[Final Verification] Faces: {fc}")
        print(f"[Final Verification] BBox: x={bb_final.xlen:.5f}, y={bb_final.ylen:.5f}, z={bb_final.zlen:.5f}")
        print(f"[Final Verification] Center: ({final_center.x:.5f}, {final_center.y:.5f}, {final_center.z:.5f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670441/gpt_generated.stl')
