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
        block_length = 1.09115
        block_width  = 1.5
        block_height = 0.361568
        cyl_diameter = 0.427203
        cyl_radius   = cyl_diameter / 2.0   # 0.2136015
        cyl_height   = 0.271176
        total_height = block_height + cyl_height  # 0.632744
    
        # --- Step 1: Create the rectangular block ---
        result = (
            cq.Workplane("XY")
            .rect(block_length, block_width)
            .extrude(block_height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = block_length * block_width * block_height
        face_count = result.faces().size()
        print(f"[Step 1 - Block] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Block] Expected:    x={block_length:.6f}, y={block_width:.6f}, z={block_height:.6f}")
        print(f"[Step 1 - Block] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Block] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Block] BBox PASS" if (
            abs(bb.xlen - block_length) < 0.001 and
            abs(bb.ylen - block_width)  < 0.001 and
            abs(bb.zlen - block_height) < 0.001
        ) else "[Step 1 - Block] BBox MISMATCH")
        print(f"[Step 1 - Block] Volume {'PASS' if abs(vol - expected_vol) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Block] Faces {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Add cylinder on top face, centered ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        block_vol = block_length * block_width * block_height
        cyl_vol   = math.pi * (cyl_radius ** 2) * cyl_height
        expected_vol2 = block_vol + cyl_vol
        face_count2 = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Cylinder] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cylinder] Expected:    x={block_length:.6f}, y={block_width:.6f}, z={total_height:.6f}")
        print(f"[Step 2 - Cylinder] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - Cylinder] Total faces: {face_count2} (expected: 8 — 6 box + 1 cyl side + 1 top circle)")
        print(f"[Step 2 - Cylinder] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Cylinder] BBox {'PASS' if abs(bb2.xlen - block_length) < 0.001 and abs(bb2.ylen - block_width) < 0.001 and abs(bb2.zlen - total_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Cylinder] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Cylinder] Cyl faces {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_f.xlen - block_length) < TOL, \
            f"X length: expected {block_length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - block_width) < TOL, \
            f"Y width: expected {block_width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - total_height) < TOL, \
            f"Z total height: expected {total_height}, got {bb_f.zlen}"
    
        # Z extents
        assert abs(bb_f.zmin) < TOL, \
            f"Z min: expected 0, got {bb_f.zmin}"
        assert abs(bb_f.zmax - total_height) < TOL, \
            f"Z max: expected {total_height}, got {bb_f.zmax}"
    
        # Volume check (block + cylinder)
        block_vol_f = block_length * block_width * block_height
        cyl_vol_f   = math.pi * (cyl_radius ** 2) * cyl_height
        expected_vol_f = block_vol_f + cyl_vol_f
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_f) / expected_vol_f < 0.01, \
            f"Volume: expected ~{expected_vol_f:.6f}, got {actual_vol:.6f}"
    
        # Face count: 6 (box) + 1 (cylinder side) + 1 (cylinder top) = 8
        # Note: the bottom of the cylinder merges with the top of the box,
        # so the top face of the box is split into: outer ring + inner circle (cylinder base)
        # Actual face count may be 8 (box bottom + 4 sides + ring top + cyl side + cyl top)
        total_faces = result.faces().size()
        assert total_faces == 8, \
            f"Total faces: expected 8, got {total_faces}"
    
        # Cylindrical face count
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 1, \
            f"Cylindrical faces: expected 1, got {cyl_face_count}"
    
        # Cylinder is centered: check center of cylindrical face
        cyl_face_center = result.faces("%Cylinder").val().Center()
        cyl_center_z = block_height + cyl_height / 2.0
        assert abs(cyl_face_center.x) < TOL, \
            f"Cylinder center X: expected 0, got {cyl_face_center.x}"
        assert abs(cyl_face_center.y) < TOL, \
            f"Cylinder center Y: expected 0, got {cyl_face_center.y}"
        assert abs(cyl_face_center.z - cyl_center_z) < TOL, \
            f"Cylinder center Z: expected {cyl_center_z:.6f}, got {cyl_face_center.z:.6f}"
    
        # Top face of cylinder at correct Z
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - total_height) < TOL, \
            f"Top face Z center: expected {total_height:.6f}, got {top_face_z:.6f}"
    
        # Check cylinder diameter via circular edges at top
        top_circle_edges = result.faces(">Z").edges("%Circle")
        assert top_circle_edges.size() == 1, \
            f"Top circular edges: expected 1, got {top_circle_edges.size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681754/gpt_generated.stl')
