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
        length = 80.0   # X dimension
        width  = 50.0   # Y dimension
        height = 20.0   # Z dimension
        fillet_r = 8.0  # corner fillet radius
    
        # --- Step 1: Create the base rectangular box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Box] Expected:    x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 1 - Base Box] Volume: {vol:.4f} | Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base Box] Face count: {face_count} (expected 6 for a plain box)")
        print(f"[Step 1 - Base Box] BBox {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base Box] Volume {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 1 - Base Box] Faces {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
    
        # --- Step 2: Select the four vertical edges (parallel to Z) and apply fillet ---
        result = result.edges("|Z").fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
    
        # Correct volume formula after filleting 4 vertical corners:
        # Each corner: the fillet removes a square corner of area r×r and replaces it
        # with a quarter-circle of area π*r²/4.
        # Removed area per corner = r² - π*r²/4
        # Total removed volume = 4 × (r² - π*r²/4) × height = (4 - π) × r² × height
        removed_vol = (4.0 - math.pi) * fillet_r**2 * height
        expected_vol2 = expected_vol - removed_vol
    
        print(f"\n[Step 2 - Fillet Edges] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Fillet Edges] Expected BBox: x={length:.2f}, y={width:.2f}, z={height:.2f}")
        print(f"[Step 2 - Fillet Edges] Volume: {vol2:.4f} | Expected ~{expected_vol2:.4f}")
        print(f"[Step 2 - Fillet Edges] Total faces: {face_count2}")
        print(f"[Step 2 - Fillet Edges] Cylindrical faces: {cyl_faces} (expected 4 — one per corner)")
        print(f"[Step 2 - Fillet Edges] Planar faces: {plane_faces} (expected 6 — top, bottom, 4 sides)")
        print(f"[Step 2 - Fillet Edges] BBox X {'PASS' if abs(bb2.xlen - length) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet Edges] BBox Y {'PASS' if abs(bb2.ylen - width) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet Edges] BBox Z {'PASS' if abs(bb2.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet Edges] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.02 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet Edges] Cyl faces {'PASS' if cyl_faces == 4 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet Edges] Plane faces {'PASS' if plane_faces == 6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box should still match the original rectangle dimensions
        assert abs(bb_f.xlen - length) < TOL, \
            f"Final X: expected {length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Final Y: expected {width}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Final Z: expected {height}, got {bb_f.zlen:.4f}"
    
        # Correct volume: box minus 4 filleted corners
        # Each corner removes (r² - π*r²/4) × h of material
        # Total removed = (4 - π) × r² × h
        removed = (4.0 - math.pi) * fillet_r**2 * height
        expected_final_vol = length * width * height - removed
        assert abs(vol_f - expected_final_vol) / expected_final_vol < 0.02, \
            f"Final volume: expected ~{expected_final_vol:.2f}, got {vol_f:.2f}"
    
        # Must have exactly 4 cylindrical faces (one per rounded corner)
        assert result.faces("%Cylinder").size() == 4, \
            f"Cylindrical faces: expected 4, got {result.faces('%Cylinder').size()}"
    
        # Must have exactly 6 planar faces (top, bottom, 4 flat sides)
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Total faces = 4 cylindrical + 6 planar = 10
        assert result.faces().size() == 10, \
            f"Total faces: expected 10, got {result.faces().size()}"
    
        # Top and bottom faces exist at correct Z positions
        assert result.faces(">Z").size() == 1, \
            f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        top_z = result.faces(">Z").val().Center().z
        bot_z = result.faces("<Z").val().Center().z
        assert abs(top_z - height / 2) < TOL, \
            f"Top face Z center: expected {height/2:.2f}, got {top_z:.4f}"
        assert abs(bot_z + height / 2) < TOL, \
            f"Bottom face Z center: expected {-height/2:.2f}, got {bot_z:.4f}"
    
        # Center of mass should be at origin (symmetric object)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y:.4f}"
        assert abs(com.z) < TOL, f"CoM Z: expected 0, got {com.z:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681463/gpt_generated.stl')
