import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys
    import os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        width  = 20.0   # mm
        length = 40.0   # mm  (length = 2 × width)
        height = 10.0   # mm  (extrusion depth)
    
        # --- Step 1: Create the 2D rectangular profile on the XY plane ---
        profile = cq.Workplane("XY").rect(length, width)
    
        # --- Debug: Step 1 ---
        # A pending wire (rect) doesn't yet have a solid, so we inspect the wire count
        wire_count = profile.wires().size()
        print(f"[Step 1 - 2D Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - 2D Profile] length={length}, width={width}, length==2*width: {length == 2*width}")
        print(f"[Step 1 - 2D Profile] {'PASS' if wire_count == 1 and length == 2*width else 'MISMATCH: check profile'}")
    
        # --- Step 2: Extrude the rectangle to create a 3D solid ---
        result = profile.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.2f}, ylen={bb.ylen:.2f}, zlen={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected:    xlen={length:.2f}, ylen={width:.2f}, zlen={height:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a box)")
        print(f"[Step 2 - Extrude] length == 2*width: {abs(bb.xlen - 2*bb.ylen) < 0.01}")
        bb_ok  = abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01
        vol_ok = abs(vol - expected_vol) < 0.01
        face_ok = face_count == 6
        print(f"[Step 2 - Extrude] {'PASS' if bb_ok and vol_ok and face_ok else 'MISMATCH: check extrusion'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen:.4f}"
    
        # Length == 2 × width
        assert abs(bb.xlen - 2 * bb.ylen) < TOL, \
            f"Length should be 2× width: xlen={bb.xlen:.4f}, 2*ylen={2*bb.ylen:.4f}"
    
        # Volume check
        expected_vol = length * width * height
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: a simple extruded rectangle → 6 planar faces
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # All faces should be planar (no cylinders, spheres, etc.)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Edge count: a box has 12 edges
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: a box has 8 vertices
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Top face at correct Z
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - height) < TOL, \
            f"Top face Z center: expected {height}, got {top_face_z:.4f}"
    
        # Bottom face at Z = 0
        bot_face_z = result.faces("<Z").val().Center().z
        assert abs(bot_face_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.0, got {bot_face_z:.4f}"
    
        # Center of mass should be at (0, 0, height/2)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x - 0.0) < TOL, \
            f"Center of mass X: expected 0.0, got {com.x:.4f}"
        assert abs(com.y - 0.0) < TOL, \
            f"Center of mass Y: expected 0.0, got {com.y:.4f}"
        assert abs(com.z - height / 2) < TOL, \
            f"Center of mass Z: expected {height/2}, got {com.z:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00031181/gpt_generated.stl')
