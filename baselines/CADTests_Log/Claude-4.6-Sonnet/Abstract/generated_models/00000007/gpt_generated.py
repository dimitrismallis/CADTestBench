import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        radius = 10.0    # mm
        height = 20.0    # mm
    
        # --- Step 1: Create a circle sketch on the XY plane ---
        result = cq.Workplane("XY").circle(radius)
    
        # --- Debug: Step 1 ---
        # A pending wire (circle) is on the stack; check wire count
        wire_count = result.size()
        print(f"[Step 1 - Circle Sketch] Items on stack: {wire_count} (expected: 1)")
        print(f"[Step 1 - Circle Sketch] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 item on stack'}")
    
        # --- Step 2: Extrude the circle to create a cylinder ---
        result = result.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * radius**2 * height
        face_count = result.faces().size()
        cyl_face_count = result.faces("%Cylinder").size()
        planar_face_count = result.faces("%Plane").size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected BBox: x={2*radius:.2f}, y={2*radius:.2f}, z={height:.2f}")
        print(f"[Step 2 - Extrude] BBox PASS: {abs(bb.xlen - 2*radius) < 0.01 and abs(bb.ylen - 2*radius) < 0.01 and abs(bb.zlen - height) < 0.01}")
    
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Volume PASS: {abs(vol - expected_vol) / expected_vol < 0.01}")
    
        print(f"[Step 2 - Extrude] Total faces: {face_count} (expected: 3 — 1 cylinder + 2 flat caps)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_face_count} (expected: 1)")
        print(f"[Step 2 - Extrude] Planar faces: {planar_face_count} (expected: 2)")
        print(f"[Step 2 - Extrude] Face count PASS: {face_count == 3 and cyl_face_count == 1 and planar_face_count == 2}")
    
        # Center of mass check — should be at (0, 0, height/2)
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Extrude] Expected CoM: (0.0000, 0.0000, {height/2:.4f})")
        print(f"[Step 2 - Extrude] CoM PASS: {abs(com.x) < 0.01 and abs(com.y) < 0.01 and abs(com.z - height/2) < 0.01}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 2 * radius) < TOL, \
            f"BBox X: expected {2*radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * radius) < TOL, \
            f"BBox Y: expected {2*radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb.zlen}"
    
        # Volume
        expected_vol = math.pi * radius**2 * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face counts
        assert result.faces().size() == 3, \
            f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Top and bottom faces at correct Z positions
        top_z = result.faces(">Z").val().Center().z
        bot_z = result.faces("<Z").val().Center().z
        assert abs(top_z - height) < TOL, \
            f"Top face Z center: expected {height}, got {top_z}"
        assert abs(bot_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.0, got {bot_z}"
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0.0, got {com.x}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0.0, got {com.y}"
        assert abs(com.z - height / 2) < TOL, \
            f"CoM Z: expected {height/2}, got {com.z}"
    
        # Circular edges — top and bottom circles
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 2, \
            f"Circular edges: expected 2, got {circ_edges}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00000007/gpt_generated.stl')
