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
        # --- Compute rhombus vertices ---
        p0 = (-0.215997, -0.071707)
        p1 = (0.283196/2 - 0.086266, -0.571139/2 + 0.128415)
        p2 = (0.283196/2 + 0.154673, 0.571139/2 - 0.103869)
        p3 = (0.283196/3 - 0.094331, 0.571139 - 0.45031)
    
        print(f"[Vertices] P0={p0}")
        print(f"[Vertices] P1={p1}")
        print(f"[Vertices] P2={p2}")
        print(f"[Vertices] P3={p3}")
    
        # --- Step 1: Create the irregular rhombus sketch and extrude ---
        # Build a closed wire from the 4 points, then extrude
        rhombus = (
            cq.Workplane("XY")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(0.493701)
        )
    
        # --- Debug: Step 1 ---
        bb1 = rhombus.val().BoundingBox()
        vol1 = rhombus.val().Volume()
        faces1 = rhombus.faces().size()
        print(f"[Step 1 - Rhombus extrude] BoundingBox: x=[{bb1.xmin:.4f}, {bb1.xmax:.4f}] xlen={bb1.xlen:.4f}")
        print(f"[Step 1 - Rhombus extrude] BoundingBox: y=[{bb1.ymin:.4f}, {bb1.ymax:.4f}] ylen={bb1.ylen:.4f}")
        print(f"[Step 1 - Rhombus extrude] BoundingBox: z=[{bb1.zmin:.4f}, {bb1.zmax:.4f}] zlen={bb1.zlen:.4f}")
        print(f"[Step 1 - Rhombus extrude] Volume: {vol1:.6f}")
        print(f"[Step 1 - Rhombus extrude] Faces: {faces1} (expected: 6 for a prism with 4-sided base)")
        print(f"[Step 1 - Rhombus extrude] Z extent check: {'PASS' if abs(bb1.zlen - 0.493701) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Create the rectangular prism for the arm ---
        # Dimensions: 0.1323 x 0.78659 x 0.203642
        # Build centered at origin first, then rotate and translate
        arm_box = (
            cq.Workplane("XY")
            .box(0.1323, 0.78659, 0.203642)
        )
    
        # --- Debug: Step 2 ---
        bb2 = arm_box.val().BoundingBox()
        vol2 = arm_box.val().Volume()
        print(f"[Step 2 - Arm box] BoundingBox: xlen={bb2.xlen:.4f}, ylen={bb2.ylen:.4f}, zlen={bb2.zlen:.4f}")
        print(f"[Step 2 - Arm box] Expected: 0.1323 x 0.78659 x 0.203642")
        print(f"[Step 2 - Arm box] Volume: {vol2:.6f} (expected: {0.1323*0.78659*0.203642:.6f})")
        print(f"[Step 2 - Arm box] Dim check: {'PASS' if abs(bb2.xlen-0.1323)<0.001 and abs(bb2.ylen-0.78659)<0.001 and abs(bb2.zlen-0.203642)<0.001 else 'MISMATCH'}")
    
        # --- Step 3: Rotate the arm by -41.7 degrees around Z-axis ---
        # Use rotate method: rotate about Z axis through origin
        arm_rotated = arm_box.rotate((0, 0, 0), (0, 0, 1), -41.7)
    
        # --- Debug: Step 3 ---
        bb3 = arm_rotated.val().BoundingBox()
        vol3 = arm_rotated.val().Volume()
        print(f"[Step 3 - Arm rotated] BoundingBox: xlen={bb3.xlen:.4f}, ylen={bb3.ylen:.4f}, zlen={bb3.zlen:.4f}")
        print(f"[Step 3 - Arm rotated] Volume: {vol3:.6f} (should be same as before: {vol2:.6f})")
        print(f"[Step 3 - Arm rotated] Volume preserved: {'PASS' if abs(vol3-vol2)<0.0001 else 'MISMATCH'}")
    
        # --- Step 4: Translate the arm to (0.223543, -0.361526, 0.301748) ---
        arm_final = arm_rotated.translate((0.223543, -0.361526, 0.301748))
    
        # --- Debug: Step 4 ---
        bb4 = arm_final.val().BoundingBox()
        vol4 = arm_final.val().Volume()
        print(f"[Step 4 - Arm translated] BoundingBox: x=[{bb4.xmin:.4f}, {bb4.xmax:.4f}]")
        print(f"[Step 4 - Arm translated] BoundingBox: y=[{bb4.ymin:.4f}, {bb4.ymax:.4f}]")
        print(f"[Step 4 - Arm translated] BoundingBox: z=[{bb4.zmin:.4f}, {bb4.zmax:.4f}]")
        print(f"[Step 4 - Arm translated] Volume: {vol4:.6f}")
        # Check center is near target translation
        center4 = arm_final.val().CenterOfBoundBox()
        print(f"[Step 4 - Arm translated] Center: ({center4.x:.4f}, {center4.y:.4f}, {center4.z:.4f})")
        print(f"[Step 4 - Arm translated] Z center check: {'PASS' if abs(center4.z - 0.301748) < 0.05 else 'MISMATCH'}")
    
        # --- Step 5: Union the rhombus body and the arm ---
        result = rhombus.union(arm_final)
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        vol5 = result.val().Volume()
        faces5 = result.faces().size()
        print(f"[Step 5 - Union] BoundingBox: x=[{bb5.xmin:.4f}, {bb5.xmax:.4f}] xlen={bb5.xlen:.4f}")
        print(f"[Step 5 - Union] BoundingBox: y=[{bb5.ymin:.4f}, {bb5.ymax:.4f}] ylen={bb5.ylen:.4f}")
        print(f"[Step 5 - Union] BoundingBox: z=[{bb5.zmin:.4f}, {bb5.zmax:.4f}] zlen={bb5.zlen:.4f}")
        print(f"[Step 5 - Union] Volume: {vol5:.6f}")
        print(f"[Step 5 - Union] Faces: {faces5}")
        # Volume should be <= sum of parts (union may overlap)
        print(f"[Step 5 - Union] Volume <= sum of parts: {'PASS' if vol5 <= vol1+vol2+0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb = result.val().BoundingBox()
    
        # X extent: should span from min of rhombus (~-0.216) to max of arm after rotation+translation
        assert bb.xmin < -0.1, f"X min too large: expected < -0.1, got {bb.xmin:.4f}"
        assert bb.xmax > 0.2, f"X max too small: expected > 0.2, got {bb.xmax:.4f}"
    
        # Y extent: should span from negative (arm translated to -0.361526) to positive
        assert bb.ymin < -0.3, f"Y min too large: expected < -0.3, got {bb.ymin:.4f}"
        assert bb.ymax > 0.1, f"Y max too small: expected > 0.1, got {bb.ymax:.4f}"
    
        # Z extent: rhombus goes 0 to 0.493701, arm is centered at z=0.301748 with height 0.203642
        assert bb.zmin < 0.05, f"Z min too large: expected near 0, got {bb.zmin:.4f}"
        assert bb.zmax > 0.45, f"Z max too small: expected > 0.45, got {bb.zmax:.4f}"
    
        # Volume: union volume should be positive and less than sum of parts
        vol_sum = vol1 + vol2
        assert vol5 > 0, f"Volume must be positive, got {vol5:.6f}"
        assert vol5 <= vol_sum + TOL, f"Union volume {vol5:.6f} exceeds sum of parts {vol_sum:.6f}"
    
        # Face count: union of two solids should have more than 6 faces
        assert faces5 > 6, f"Expected more than 6 faces after union, got {faces5}"
    
        # Rhombus body Z extent check
        assert abs(bb1.zlen - 0.493701) < TOL, f"Rhombus Z height: expected 0.493701, got {bb1.zlen:.6f}"
    
        # Arm box volume check
        expected_arm_vol = 0.1323 * 0.78659 * 0.203642
        assert abs(vol2 - expected_arm_vol) / expected_arm_vol < 0.01, \
            f"Arm volume: expected {expected_arm_vol:.6f}, got {vol2:.6f}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00999374/gpt_generated.stl')
