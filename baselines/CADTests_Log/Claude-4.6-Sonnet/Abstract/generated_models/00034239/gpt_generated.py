import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Base rectangle extruded ---
        plate_l = 100.0
        plate_w = 60.0
        plate_h = 10.0
    
        result = cq.Workplane("XY").rect(plate_l, plate_w).extrude(plate_h)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = plate_l * plate_w * plate_h
        face_count = result.faces().size()
        print(f"[Step 1 - Base plate] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base plate] Expected: {plate_l} x {plate_w} x {plate_h}")
        print(f"[Step 1 - Base plate] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base plate] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base plate] {'PASS' if abs(bb.xlen - plate_l) < 0.01 and abs(bb.ylen - plate_w) < 0.01 and abs(bb.zlen - plate_h) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Large center circle hole (through-hole) ---
        large_hole_d = 30.0
        large_hole_r = large_hole_d / 2.0
    
        result = (
            result
            .faces(">Z").workplane()
            .moveTo(0, 0)
            .hole(large_hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        large_hole_vol = math.pi * large_hole_r**2 * plate_h
        expected_vol_step2 = plate_l * plate_w * plate_h - large_hole_vol
        print(f"[Step 2 - Large center hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Large center hole] Volume: {vol:.2f} (expected: {expected_vol_step2:.2f})")
        print(f"[Step 2 - Large center hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Large center hole] {'PASS' if abs(vol - expected_vol_step2) < 1.0 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Small left circle hole ---
        small_hole_d = 12.0
        small_hole_r = small_hole_d / 2.0
        left_x = -35.0
        right_x = 35.0
    
        result = (
            result
            .faces(">Z").workplane()
            .moveTo(left_x, 0)
            .hole(small_hole_d)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        small_hole_vol = math.pi * small_hole_r**2 * plate_h
        expected_vol_step3 = expected_vol_step2 - small_hole_vol
        print(f"[Step 3 - Small left hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Small left hole] Volume: {vol:.2f} (expected: {expected_vol_step3:.2f})")
        print(f"[Step 3 - Small left hole] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 3 - Small left hole] {'PASS' if abs(vol - expected_vol_step3) < 1.0 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Small right circle hole ---
        result = (
            result
            .faces(">Z").workplane()
            .moveTo(right_x, 0)
            .hole(small_hole_d)
        )
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        expected_vol_step4 = expected_vol_step3 - small_hole_vol
        print(f"[Step 4 - Small right hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 4 - Small right hole] Volume: {vol:.2f} (expected: {expected_vol_step4:.2f})")
        print(f"[Step 4 - Small right hole] Cylindrical faces: {cyl_faces} (expected: 3)")
        print(f"[Step 4 - Small right hole] {'PASS' if abs(vol - expected_vol_step4) < 1.0 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.5
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - plate_l) < 0.01, f"X length: expected {plate_l}, got {bb.xlen}"
        assert abs(bb.ylen - plate_w) < 0.01, f"Y length: expected {plate_w}, got {bb.ylen}"
        assert abs(bb.zlen - plate_h) < 0.01, f"Z length: expected {plate_h}, got {bb.zlen}"
    
        # Volume check
        solid_vol = plate_l * plate_w * plate_h
        large_hole_vol = math.pi * large_hole_r**2 * plate_h
        small_hole_vol_each = math.pi * small_hole_r**2 * plate_h
        expected_final_vol = solid_vol - large_hole_vol - 2 * small_hole_vol_each
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) < TOL, (
            f"Volume: expected {expected_final_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # Cylindrical face count: 3 holes → 3 cylindrical faces
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 3, f"Cylindrical faces: expected 3, got {cyl_count}"
    
        # Planar face count: top + bottom + 4 sides = 6 planar faces
        plane_count = result.faces("%Plane").size()
        assert plane_count == 6, f"Planar faces: expected 6, got {plane_count}"
    
        # Total face count: 6 planar + 3 cylindrical = 9
        total_faces = result.faces().size()
        assert total_faces == 9, f"Total faces: expected 9, got {total_faces}"
    
        # Center of mass should be near (0, 0, plate_h/2) — symmetric holes
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.4f}"
        assert abs(com.z - plate_h / 2) < TOL, f"Center of mass Z: expected {plate_h/2}, got {com.z:.4f}"
    
        # Verify large hole is present at center using facesIntersectedByLine
        center_line_faces = result.val().facesIntersectedByLine((0, 0, -1), (0, 0, 1))
        # A line through center should NOT intersect any face (it passes through the hole)
        print(f"[Final] Faces intersected by line through center hole: {len(center_line_faces)} (expected 0 — open hole)")
        assert len(center_line_faces) == 0, (
            f"Center hole check: expected 0 faces intersected (hole is open), got {len(center_line_faces)}"
        )
    
        # Verify small left hole is present
        left_line_faces = result.val().facesIntersectedByLine((left_x, 0, -1), (0, 0, 1))
        print(f"[Final] Faces intersected by line through left hole: {len(left_line_faces)} (expected 0 — open hole)")
        assert len(left_line_faces) == 0, (
            f"Left hole check: expected 0 faces intersected (hole is open), got {len(left_line_faces)}"
        )
    
        # Verify small right hole is present
        right_line_faces = result.val().facesIntersectedByLine((right_x, 0, -1), (0, 0, 1))
        print(f"[Final] Faces intersected by line through right hole: {len(right_line_faces)} (expected 0 — open hole)")
        assert len(right_line_faces) == 0, (
            f"Right hole check: expected 0 faces intersected (hole is open), got {len(right_line_faces)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00034239/gpt_generated.stl')
