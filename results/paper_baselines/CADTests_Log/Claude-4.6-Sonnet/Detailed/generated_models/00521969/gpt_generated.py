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
        length = 0.74999   # X dimension
        width  = 0.73843   # Y dimension
        height = 0.11078   # Z extrusion height
        fillet_r = 0.038   # fillet radius on edges
    
        # --- Step 1: Create a plain rectangle and extrude it ---
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        face_count1 = result.faces().size()
        print(f"[Step 1 - Box] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Box] Expected: {length:.5f} x {width:.5f} x {height:.5f}")
        print(f"[Step 1 - Box] Volume: {vol1:.6f} (expected: {length*width*height:.6f})")
        print(f"[Step 1 - Box] Face count: {face_count1} (expected: 6 for a box)")
        print(f"[Step 1 - Box] {'PASS' if abs(bb1.xlen - length) < 0.001 and abs(bb1.ylen - width) < 0.001 and abs(bb1.zlen - height) < 0.001 else 'MISMATCH: box dimensions wrong'}")
    
        # --- Step 2: Fillet all edges with radius 0.038 ---
        # This creates a "rounded square" shape with all edges rounded
        # Max fillet radius is limited by min(height/2) = 0.05539, so 0.038 is valid
        result_filleted = result.edges().fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        bb2 = result_filleted.val().BoundingBox()
        vol2 = result_filleted.val().Volume()
        face_count2 = result_filleted.faces().size()
        print(f"[Step 2 - Fillet all edges] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Fillet all edges] Volume: {vol2:.6f} (should be less than {vol1:.6f})")
        print(f"[Step 2 - Fillet all edges] Face count: {face_count2}")
        cyl_faces2 = result_filleted.faces("%Cylinder").size()
        print(f"[Step 2 - Fillet all edges] Cylindrical faces: {cyl_faces2}")
        print(f"[Step 2 - Fillet all edges] {'PASS' if vol2 < vol1 else 'MISMATCH: fillet did not reduce volume'}")
        print(f"[Step 2 - Fillet all edges] BBox still matches: {'PASS' if abs(bb2.xlen - length) < 0.001 and abs(bb2.ylen - width) < 0.001 and abs(bb2.zlen - height) < 0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.005
        bb = result_filleted.val().BoundingBox()
    
        # Bounding box should still match original dimensions (fillet removes corners but bbox stays same)
        assert abs(bb.xlen - length) < TOL, f"X dimension: expected ~{length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y dimension: expected ~{width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z dimension: expected ~{height}, got {bb.zlen}"
    
        # Volume should be positive and less than the bounding box volume (due to fillets)
        vol = result_filleted.val().Volume()
        bbox_vol = length * width * height
        assert vol > 0, f"Volume must be positive, got {vol}"
        assert vol < bbox_vol, f"Volume {vol} should be less than bounding box volume {bbox_vol}"
    
        # Volume should be reasonable (at least 80% of bounding box)
        assert vol > 0.8 * bbox_vol, f"Volume {vol:.6f} seems too small vs bbox {bbox_vol:.6f}"
    
        # Should have cylindrical faces from the filleted edges
        cyl_count = result_filleted.faces("%Cylinder").size()
        assert cyl_count >= 4, f"Should have at least 4 cylindrical faces from filleted edges, got {cyl_count}"
    
        # Should have more faces than a plain box (6) due to fillets
        face_count = result_filleted.faces().size()
        assert face_count > 6, f"Face count should be > 6 due to fillets, got {face_count}"
    
        # Center of mass should be near the geometric center
        com = cq.Shape.centerOfMass(result_filleted.val())
        print(f"[Final] Center of mass: ({com.x:.5f}, {com.y:.5f}, {com.z:.5f})")
        assert abs(com.x) < TOL, f"CoM X should be ~0, got {com.x}"
        assert abs(com.y) < TOL, f"CoM Y should be ~0, got {com.y}"
        assert abs(com.z - height/2) < TOL, f"CoM Z should be ~{height/2:.5f}, got {com.z}"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] Dimensions: {bb.xlen:.5f} x {bb.ylen:.5f} x {bb.zlen:.5f}")
        print(f"[Final] Volume: {vol:.6f}")
        print(f"[Final] Faces: {face_count}, Cylindrical: {cyl_count}")
    
        return result_filleted
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00521969/gpt_generated.stl')
