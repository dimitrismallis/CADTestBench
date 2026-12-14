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
        length = 0.75
        width  = 0.1875
        height = 0.00391
        hole_diameter = 0.12512
        hole_radius   = hole_diameter / 2.0  # 0.06256
    
        # --- Step 1: Create the rectangular base block ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_step1 = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Block] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base Block] Expected:    x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 1 - Base Block] Volume: {vol:.8f} (expected: {expected_vol_step1:.8f})")
        print(f"[Step 1 - Base Block] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Block] BBox X: {'PASS' if abs(bb.xlen - length) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Base Block] BBox Y: {'PASS' if abs(bb.ylen - width)  < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Base Block] BBox Z: {'PASS' if abs(bb.zlen - height) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Base Block] Volume: {'PASS' if abs(vol - expected_vol_step1) < 1e-8 else 'MISMATCH'}")
        print(f"[Step 1 - Base Block] Faces:  {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Add a circular through-hole at the center ---
        # The box is centered at origin, so the hole goes at (0, 0) on the top face workplane
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * (hole_radius ** 2) * height
        expected_vol_step2 = expected_vol_step1 - hole_vol
        face_count2 = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hole] Expected:    x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 2 - Hole] Volume: {vol2:.8f} (expected: {expected_vol_step2:.8f})")
        print(f"[Step 2 - Hole] Total faces: {face_count2} (expected: 8 — 6 box faces + 2 hole caps replaced by cylinder)")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Hole] BBox X: {'PASS' if abs(bb2.xlen - length) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] BBox Y: {'PASS' if abs(bb2.ylen - width)  < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] BBox Z: {'PASS' if abs(bb2.zlen - height) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] Volume: {'PASS' if abs(vol2 - expected_vol_step2) / expected_vol_step2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] Cyl faces: {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - length) < TOL, \
            f"Final X length: expected {length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - width) < TOL, \
            f"Final Y width: expected {width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Final Z height: expected {height}, got {bb_final.zlen}"
    
        # Volume check (within 1% tolerance for floating point)
        block_vol = length * width * height
        hole_vol_final = math.pi * (hole_radius ** 2) * height
        expected_final_vol = block_vol - hole_vol_final
        actual_vol = result.val().Volume()
        vol_rel_err = abs(actual_vol - expected_final_vol) / expected_final_vol
        assert vol_rel_err < 0.01, \
            f"Final volume: expected ~{expected_final_vol:.8f}, got {actual_vol:.8f} (rel err={vol_rel_err:.4f})"
    
        # Face count: box has 6 faces; hole removes 2 circular patches from top/bottom
        # and adds 1 cylindrical face → net = 6 - 2 + 1 + 2 = 7
        # Actually: top face gets a hole (ring), bottom face gets a hole (ring), + 1 cylinder = 7 total
        final_face_count = result.faces().size()
        assert final_face_count == 7, \
            f"Final face count: expected 7, got {final_face_count}"
    
        # Cylindrical face check (the hole wall)
        final_cyl_faces = result.faces("%Cylinder").size()
        assert final_cyl_faces == 1, \
            f"Cylindrical faces: expected 1, got {final_cyl_faces}"
    
        # Hole is centered: check that the center of the solid is at (0, 0, 0)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z}"
    
        # Verify hole exists: a point at the center of the block (inside the hole) should NOT be inside the solid
        hole_center_point = (0.0, 0.0, 0.0)
        is_inside = result.val().isInside(hole_center_point)
        assert not is_inside, \
            f"Center point should be inside the hole (not solid), but isInside returned {is_inside}"
    
        # Verify a point clearly inside the solid material IS inside
        solid_point = (length / 2 - 0.01, 0.0, 0.0)
        is_solid = result.val().isInside(solid_point)
        assert is_solid, \
            f"Point in solid material should be inside, but isInside returned {is_solid}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] BBox: {bb_final.xlen:.6f} x {bb_final.ylen:.6f} x {bb_final.zlen:.6f}")
        print(f"[Final Verification] Volume: {actual_vol:.8f} (expected: {expected_final_vol:.8f})")
        print(f"[Final Verification] Faces: {final_face_count}, Cylindrical: {final_cyl_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00000633/gpt_generated.stl')
