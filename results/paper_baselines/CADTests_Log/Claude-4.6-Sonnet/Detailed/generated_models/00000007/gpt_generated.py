import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Create workplane and draw circle with radius 0.75 ---
        radius = 0.75
        height = 0.20923
    
        wp = cq.Workplane("XY").circle(radius)
    
        # --- Debug: Step 1 ---
        wire_count = wp.size()
        print(f"[Step 1 - Circle Sketch] Items on stack: {wire_count}")
        print(f"[Step 1 - Circle Sketch] Expected: 1 pending wire (circle)")
        print(f"[Step 1 - Circle Sketch] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 item on stack'}")
    
        # --- Step 2: Extrude the circle to create a cylinder ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.5f}, ylen={bb.ylen:.5f}, zlen={bb.zlen:.5f}")
        print(f"[Step 2 - Extrude] Expected: xlen={2*radius:.5f}, ylen={2*radius:.5f}, zlen={height:.5f}")
    
        expected_vol = math.pi * radius**2 * height
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.6f}")
        print(f"[Step 2 - Extrude] Expected Volume: {expected_vol:.6f}")
        vol_match = abs(actual_vol - expected_vol) / expected_vol < 0.001
        print(f"[Step 2 - Extrude] Volume check: {'PASS' if vol_match else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"\n[Step 2 - Extrude] Face count: {face_count} (expected: 3)")
        print(f"[Step 2 - Extrude] Face count check: {'PASS' if face_count == 3 else 'MISMATCH'}")
    
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Extrude] Cylindrical face check: {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 2 — top and bottom)")
        print(f"[Step 2 - Extrude] Planar face check: {'PASS' if planar_faces == 2 else 'MISMATCH'}")
    
        circular_edges = result.edges("%Circle").size()
        print(f"[Step 2 - Extrude] Circular edges: {circular_edges} (expected: 2 — top and bottom circles)")
        print(f"[Step 2 - Extrude] Circular edge check: {'PASS' if circular_edges == 2 else 'MISMATCH'}")
    
        # Bounding box checks
        bb_x_ok = abs(bb.xlen - 2 * radius) < 0.001
        bb_y_ok = abs(bb.ylen - 2 * radius) < 0.001
        bb_z_ok = abs(bb.zlen - height) < 0.001
        print(f"\n[Step 2 - Extrude] BBox X check: {'PASS' if bb_x_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Y check: {'PASS' if bb_y_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Z check: {'PASS' if bb_z_ok else 'MISMATCH'}")
    
        # Center of mass check (should be at origin x=0, y=0, z=height/2)
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Extrude] Center of mass: ({com.x:.5f}, {com.y:.5f}, {com.z:.5f})")
        print(f"[Step 2 - Extrude] Expected CoM: (0.00000, 0.00000, {height/2:.5f})")
        com_ok = abs(com.x) < 0.001 and abs(com.y) < 0.001 and abs(com.z - height / 2) < 0.001
        print(f"[Step 2 - Extrude] CoM check: {'PASS' if com_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - 2 * radius) < TOL, \
            f"BBox X: expected {2*radius:.5f}, got {bb.xlen:.5f}"
        assert abs(bb.ylen - 2 * radius) < TOL, \
            f"BBox Y: expected {2*radius:.5f}, got {bb.ylen:.5f}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height:.5f}, got {bb.zlen:.5f}"
    
        # Volume
        expected_vol = math.pi * radius**2 * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face counts
        assert result.faces().size() == 3, \
            f"Face count: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Circular edges
        assert result.edges("%Circle").size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Top and bottom face positions
        top_z = result.faces(">Z").val().Center().z
        bot_z = result.faces("<Z").val().Center().z
        assert abs(top_z - height) < TOL, \
            f"Top face Z center: expected {height:.5f}, got {top_z:.5f}"
        assert abs(bot_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.00000, got {bot_z:.5f}"
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x:.5f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y:.5f}"
        assert abs(com.z - height / 2) < TOL, \
            f"CoM Z: expected {height/2:.5f}, got {com.z:.5f}"
    
        # Containment check: point at center mid-height should be inside
        mid_point = (0.0, 0.0, height / 2)
        assert result.val().isInside(mid_point), \
            f"Center point {mid_point} should be inside the cylinder"
    
        # Containment check: point outside radius should NOT be inside
        outside_point = (radius + 0.1, 0.0, height / 2)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the cylinder"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00000007/gpt_generated.stl')
