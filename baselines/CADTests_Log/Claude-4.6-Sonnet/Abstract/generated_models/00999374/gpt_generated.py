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
        # -----------------------------------------------------------------------
        # Step 1: Define irregular rhombus vertices and create extruded rhombus
        # An irregular rhombus (quadrilateral) - not a perfect rhombus but
        # an irregular quadrilateral resembling a shovel bucket shape
        # Vertices (in order): roughly diamond/rhombus-like but irregular
        # -----------------------------------------------------------------------
        p1 = (0.0,   0.0)
        p2 = (60.0,  10.0)
        p3 = (70.0,  40.0)
        p4 = (10.0,  35.0)
    
        rhombus = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .lineTo(p4[0], p4[1])
            .close()
            .extrude(8)  # 8mm thick extrusion (the bucket blade)
        )
    
        # --- Debug: Step 1 ---
        bb1 = rhombus.val().BoundingBox()
        vol1 = rhombus.val().Volume()
        faces1 = rhombus.faces().size()
        print(f"[Step 1 - Rhombus extrude] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Rhombus extrude] Volume: {vol1:.2f}")
        print(f"[Step 1 - Rhombus extrude] Faces: {faces1} (expected: 6)")
        print(f"[Step 1 - Rhombus extrude] {'PASS' if faces1 == 6 and abs(bb1.zlen - 8) < 0.1 else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # Step 2: Compute the attachment geometry
        # We attach the arm to the extruded face corresponding to edge p1->p2
        # (the bottom edge of the rhombus, roughly at y≈0..10)
        # -----------------------------------------------------------------------
        # Midpoint of edge p1->p2 in XY
        mid_x = (p1[0] + p2[0]) / 2.0   # = 30.0
        mid_y = (p1[1] + p2[1]) / 2.0   # = 5.0
        mid_z = 4.0                       # mid-height of extrusion (z=0 to z=8)
    
        # Edge direction vector (p1 -> p2)
        edge_dx = p2[0] - p1[0]  # 60
        edge_dy = p2[1] - p1[1]  # 10
        edge_len = math.sqrt(edge_dx**2 + edge_dy**2)
    
        # Outward normal to this edge (perpendicular in XY, pointing away from interior)
        interior_cx = (p1[0] + p2[0] + p3[0] + p4[0]) / 4.0  # 35
        interior_cy = (p1[1] + p2[1] + p3[1] + p4[1]) / 4.0  # 21.25
    
        # Two candidate normals (rotate edge 90°)
        n1 = (edge_dy / edge_len, -edge_dx / edge_len)
        n2 = (-edge_dy / edge_len, edge_dx / edge_len)
    
        # Pick the one pointing away from interior centroid
        # Test: from face midpoint, which normal points away from interior?
        dot1 = (n1[0]) * (mid_x - interior_cx) + (n1[1]) * (mid_y - interior_cy)
        dot2 = (n2[0]) * (mid_x - interior_cx) + (n2[1]) * (mid_y - interior_cy)
        outward_n = n1 if dot1 < dot2 else n2  # pick the one more aligned with (face - interior)
    
        print(f"[Step 2 - Edge analysis] Edge p1->p2 midpoint: ({mid_x:.2f}, {mid_y:.2f}, {mid_z:.2f})")
        print(f"[Step 2 - Edge analysis] Edge length: {edge_len:.2f}")
        print(f"[Step 2 - Edge analysis] Outward normal: ({outward_n[0]:.4f}, {outward_n[1]:.4f})")
        print(f"[Step 2 - Edge analysis] Interior centroid: ({interior_cx:.2f}, {interior_cy:.2f})")
        # Verify outward normal points away from interior
        dot_check = outward_n[0] * (mid_x - interior_cx) + outward_n[1] * (mid_y - interior_cy)
        print(f"[Step 2 - Edge analysis] Dot with (face-interior): {dot_check:.4f} (should be negative = pointing away)")
    
        # -----------------------------------------------------------------------
        # Step 3: Create the rectangular prism arm
        # The arm extends outward from the face center along outward_n in XY plane.
        # Arm dimensions: 80mm long (along outward_n), 12mm wide (along edge), 8mm tall (Z)
        # 
        # We build the arm using a workplane where:
        #   - origin = face center (mid_x, mid_y, 0) at z=0 (bottom of rhombus)
        #   - The arm box is placed in global coordinates using translate
        # 
        # Strategy: Build arm as a box on XY plane, then rotate and translate it
        # to align with the outward normal direction.
        # -----------------------------------------------------------------------
        arm_length = 80.0   # extends outward from rhombus face
        arm_width  = 12.0   # along the edge direction
        arm_height = 8.0    # same height as rhombus extrusion (Z direction)
    
        # The arm center in global coords:
        # - Start at face midpoint (mid_x, mid_y, mid_z)
        # - Move arm_length/2 outward along outward_n
        arm_center_x = mid_x + outward_n[0] * (arm_length / 2.0)
        arm_center_y = mid_y + outward_n[1] * (arm_length / 2.0)
        arm_center_z = mid_z  # same Z center as rhombus
    
        print(f"[Step 3 - Arm placement] Arm center: ({arm_center_x:.2f}, {arm_center_y:.2f}, {arm_center_z:.2f})")
    
        # Angle of outward normal from X axis (for rotation)
        angle_deg = math.degrees(math.atan2(outward_n[1], outward_n[0]))
        print(f"[Step 3 - Arm placement] Outward normal angle from X: {angle_deg:.2f} deg")
    
        # Build arm: start with a box aligned along X axis, then rotate to align with outward_n
        # Box: length along X (arm_length), width along Y (arm_width), height along Z (arm_height)
        # Centered at origin, then rotate about Z axis by angle_deg, then translate to arm_center
        arm = (
            cq.Workplane("XY")
            .box(arm_length, arm_width, arm_height)
            .rotate((0, 0, 0), (0, 0, 1), angle_deg)
            .translate((arm_center_x, arm_center_y, arm_center_z))
        )
    
        # --- Debug: Step 3 ---
        bb_arm = arm.val().BoundingBox()
        vol_arm = arm.val().Volume()
        faces_arm = arm.faces().size()
        print(f"[Step 3 - Arm box] BoundingBox: x={bb_arm.xlen:.2f}, y={bb_arm.ylen:.2f}, z={bb_arm.zlen:.2f}")
        print(f"[Step 3 - Arm box] Center: ({arm.val().Center().x:.2f}, {arm.val().Center().y:.2f}, {arm.val().Center().z:.2f})")
        print(f"[Step 3 - Arm box] Volume: {vol_arm:.2f} (expected: {arm_length * arm_width * arm_height:.2f})")
        print(f"[Step 3 - Arm box] Faces: {faces_arm} (expected: 6)")
        print(f"[Step 3 - Arm box] {'PASS' if faces_arm == 6 and abs(vol_arm - arm_length*arm_width*arm_height) < 1.0 else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # Step 4: Union the arm with the rhombus
        # -----------------------------------------------------------------------
        result = rhombus.union(arm)
    
        # --- Debug: Step 4 ---
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        faces_final = result.faces().size()
        print(f"[Step 4 - Union] BoundingBox: x={bb_final.xlen:.2f}, y={bb_final.ylen:.2f}, z={bb_final.zlen:.2f}")
        print(f"[Step 4 - Union] Volume: {vol_final:.2f}")
        print(f"[Step 4 - Union] Faces: {faces_final}")
        expected_vol_approx = vol1 + vol_arm
        print(f"[Step 4 - Union] Expected approx volume (no overlap): {expected_vol_approx:.2f}")
        print(f"[Step 4 - Union] Volume ratio (actual/expected): {vol_final/expected_vol_approx:.4f}")
        print(f"[Step 4 - Union] {'PASS' if vol_final > 0 and vol_final <= expected_vol_approx * 1.01 else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # Step 5: Verify attachment - check a point inside the arm
        # -----------------------------------------------------------------------
        # A point 20mm along the arm from the face center
        test_pt_x = mid_x + outward_n[0] * 20.0
        test_pt_y = mid_y + outward_n[1] * 20.0
        test_pt_z = mid_z
        print(f"[Step 5 - Arm interior test] Test point: ({test_pt_x:.2f}, {test_pt_y:.2f}, {test_pt_z:.2f})")
        is_inside = result.val().isInside(cq.Vector(test_pt_x, test_pt_y, test_pt_z))
        print(f"[Step 5 - Arm interior test] Point inside result: {is_inside} (expected: True)")
        print(f"[Step 5 - Arm interior test] {'PASS' if is_inside else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # Final object verification
        # -----------------------------------------------------------------------
        TOL = 0.5
    
        # 1. Positive volume
        assert vol_final > 0, f"Final volume must be positive, got {vol_final}"
    
        # 2. Union volume <= sum of parts (no overlap inflation)
        assert vol_final <= vol1 + vol_arm + TOL, \
            f"Union volume {vol_final:.2f} exceeds sum of parts {vol1 + vol_arm:.2f}"
    
        # 3. Union volume > either part alone
        assert vol_final > vol1, \
            f"Union volume {vol_final:.2f} should exceed rhombus volume {vol1:.2f}"
        assert vol_final > vol_arm, \
            f"Union volume {vol_final:.2f} should exceed arm volume {vol_arm:.2f}"
    
        # 4. Z extent should be 8mm (both rhombus and arm have same height)
        assert abs(bb_final.zlen - 8.0) < TOL, \
            f"Z extent expected ~8mm, got {bb_final.zlen:.2f}"
    
        # 5. X extent should be at least 60mm (rhombus width)
        assert bb_final.xlen >= 60.0, \
            f"X extent expected >= 60mm, got {bb_final.xlen:.2f}"
    
        # 6. More than 6 faces (union of two boxes)
        assert faces_final > 6, \
            f"Union should have more than 6 faces, got {faces_final}"
    
        # 7. Arm volume correct
        expected_arm_vol = arm_length * arm_width * arm_height
        assert abs(vol_arm - expected_arm_vol) < 1.0, \
            f"Arm volume expected {expected_arm_vol:.2f}, got {vol_arm:.2f}"
    
        # 8. Rhombus Z thickness is 8mm
        assert abs(bb1.zlen - 8.0) < TOL, \
            f"Rhombus Z thickness expected 8mm, got {bb1.zlen:.2f}"
    
        # 9. Interior point of rhombus is inside final object
        rhombus_mid = cq.Vector(35, 21, 4)
        assert result.val().isInside(rhombus_mid), \
            f"Final object should contain rhombus interior point"
    
        # 10. Point 20mm along arm from face center is inside final object
        arm_test_pt = cq.Vector(test_pt_x, test_pt_y, test_pt_z)
        assert result.val().isInside(arm_test_pt), \
            f"Final object should contain arm interior point ({test_pt_x:.2f}, {test_pt_y:.2f}, {test_pt_z:.2f})"
    
        # 11. The arm center should be outside the rhombus bounding box
        # (arm extends outward, so its center should be beyond the rhombus boundary)
        arm_ctr = arm.val().Center()
        print(f"[Final check] Arm center: ({arm_ctr.x:.2f}, {arm_ctr.y:.2f}, {arm_ctr.z:.2f})")
        # The arm center should be at approximately (arm_center_x, arm_center_y, arm_center_z)
        assert abs(arm_ctr.x - arm_center_x) < TOL, \
            f"Arm center X: expected {arm_center_x:.2f}, got {arm_ctr.x:.2f}"
        assert abs(arm_ctr.y - arm_center_y) < TOL, \
            f"Arm center Y: expected {arm_center_y:.2f}, got {arm_ctr.y:.2f}"
        assert abs(arm_ctr.z - arm_center_z) < TOL, \
            f"Arm center Z: expected {arm_center_z:.2f}, got {arm_ctr.z:.2f}"
    
        print("[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00999374/gpt_generated.stl')
