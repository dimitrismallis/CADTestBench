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
        outer_radius = 20.0      # outer circle radius
        extrude_height = 5.0     # small extrusion height
        hole_radius = outer_radius / 2.0  # half of original = 10mm
        hole_diameter = hole_radius * 2.0  # = 20mm
    
        # --- Step 1: Draw a circle and extrude it ---
        result = cq.Workplane("XY").circle(outer_radius).extrude(extrude_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_solid = math.pi * (outer_radius ** 2) * extrude_height
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Base Disk] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Base Disk] Expected BBox: x={outer_radius*2:.1f}, y={outer_radius*2:.1f}, z={extrude_height:.1f}")
        print(f"[Step 1 - Base Disk] Volume: {vol:.3f}, Expected: {expected_vol_solid:.3f}")
        print(f"[Step 1 - Base Disk] Face count: {face_count} (expected 3: top, bottom, side cylinder)")
        print(f"[Step 1 - Base Disk] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Base Disk] BBox PASS" if (
            abs(bb.xlen - outer_radius*2) < 0.01 and
            abs(bb.ylen - outer_radius*2) < 0.01 and
            abs(bb.zlen - extrude_height) < 0.01
        ) else "[Step 1 - Base Disk] BBox MISMATCH")
        print(f"[Step 1 - Base Disk] Volume PASS" if abs(vol - expected_vol_solid) / expected_vol_solid < 0.01
              else f"[Step 1 - Base Disk] Volume MISMATCH")
    
        # --- Step 2: Create a circular hole at the center with radius = half of original ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)  # hole() takes diameter, depth defaults to through-all
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol_annular = math.pi * (outer_radius**2 - hole_radius**2) * extrude_height
        face_count2 = result.faces().size()
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Center Hole] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Center Hole] Expected BBox: x={outer_radius*2:.1f}, y={outer_radius*2:.1f}, z={extrude_height:.1f}")
        print(f"[Step 2 - Center Hole] Volume: {vol2:.3f}, Expected (annular): {expected_vol_annular:.3f}")
        print(f"[Step 2 - Center Hole] Face count: {face_count2} (expected 4: top, bottom, outer cyl, inner cyl)")
        print(f"[Step 2 - Center Hole] Cylindrical faces: {cyl_faces2} (expected 2: outer + inner)")
        print(f"[Step 2 - Center Hole] BBox PASS" if (
            abs(bb2.xlen - outer_radius*2) < 0.01 and
            abs(bb2.ylen - outer_radius*2) < 0.01 and
            abs(bb2.zlen - extrude_height) < 0.01
        ) else "[Step 2 - Center Hole] BBox MISMATCH")
        print(f"[Step 2 - Center Hole] Volume PASS" if abs(vol2 - expected_vol_annular) / expected_vol_annular < 0.01
              else f"[Step 2 - Center Hole] Volume MISMATCH")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - outer_radius * 2) < TOL, \
            f"X extent: expected {outer_radius*2:.2f}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - outer_radius * 2) < TOL, \
            f"Y extent: expected {outer_radius*2:.2f}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - extrude_height) < TOL, \
            f"Z extent (height): expected {extrude_height:.2f}, got {bb_final.zlen:.4f}"
    
        # Volume check: annular disk = π*(R²-r²)*h
        expected_vol = math.pi * (outer_radius**2 - hole_radius**2) * extrude_height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: top flat annular, bottom flat annular, outer cylinder, inner cylinder = 4
        total_faces = result.faces().size()
        assert total_faces == 4, \
            f"Face count: expected 4 (top, bottom, outer cyl, inner cyl), got {total_faces}"
    
        # Cylindrical face count: 2 (outer wall + inner hole wall)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, \
            f"Cylindrical faces: expected 2, got {cyl_face_count}"
    
        # Planar face count: 2 (top and bottom annular faces)
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count == 2, \
            f"Planar faces: expected 2, got {planar_face_count}"
    
        # Center of mass should be at (0, 0, height/2) for a symmetric annular disk
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.4f}"
        assert abs(com.z - extrude_height / 2.0) < TOL, \
            f"Center of mass Z: expected {extrude_height/2.0:.2f}, got {com.z:.4f}"
    
        # The center point (0, 0, height/2) should NOT be inside the solid (it's the hole)
        center_point = (0.0, 0.0, extrude_height / 2.0)
        assert not result.val().isInside(center_point), \
            "Center point should be inside the hole, not inside the solid"
    
        # A point at mid-radius should be inside the solid
        mid_radius = (outer_radius + hole_radius) / 2.0  # = 15mm
        mid_point = (mid_radius, 0.0, extrude_height / 2.0)
        assert result.val().isInside(mid_point), \
            f"Mid-radius point {mid_point} should be inside the solid annular region"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670817/gpt_generated.stl')
