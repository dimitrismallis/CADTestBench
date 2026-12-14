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
        block_length = 80.0   # X
        block_width  = 40.0   # Y
        block_height = 20.0   # Z
    
        cyl_diameter = block_length / 4.0   # = 20 mm
        cyl_radius   = cyl_diameter / 2.0   # = 10 mm
        cyl_height   = 30.0                 # Z extrusion upward
    
        total_height = block_height + cyl_height  # = 50 mm
    
        # --- Step 1: Draw rectangle sketch and extrude to form base block ---
        result = cq.Workplane("XY").rect(block_length, block_width).extrude(block_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = block_length * block_width * block_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Block] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Block] Expected:    x={block_length:.2f}, y={block_width:.2f}, z={block_height:.2f}")
        print(f"[Step 1 - Base Block] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base Block] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Block] {'PASS' if abs(bb.xlen - block_length) < 0.01 and abs(bb.ylen - block_width) < 0.01 and abs(bb.zlen - block_height) < 0.01 else 'MISMATCH: block dimensions wrong'}")
        print(f"[Step 1 - Base Block] Volume {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        # --- Step 2: Select top face, place circle at center, extrude upward ---
        result = (
            result
            .faces(">Z")          # select top face of block
            .workplane()          # set workplane at top face
            .circle(cyl_radius)   # draw circle centered at workplane origin (center of top face)
            .extrude(cyl_height)  # extrude upward to form cylinder
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        block_vol = block_length * block_width * block_height
        cyl_vol   = math.pi * (cyl_radius ** 2) * cyl_height
        expected_vol2 = block_vol + cyl_vol
        face_count2 = result.faces().size()
        cyl_faces   = result.faces("%Cylinder").size()
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cylinder] Expected:    x={block_length:.2f}, y={block_width:.2f}, z={total_height:.2f}")
        print(f"[Step 2 - Cylinder] Volume: {vol2:.4f} (expected: {expected_vol2:.4f})")
        print(f"[Step 2 - Cylinder] Total faces: {face_count2}")
        print(f"[Step 2 - Cylinder] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Cylinder] Planar faces: {planar_faces} (expected: 7: 4 sides + bottom + annular top + cylinder top)")
        print(f"[Step 2 - Cylinder] BBox Z {'PASS' if abs(bb2.zlen - total_height) < 0.01 else 'MISMATCH: total height wrong'}")
        print(f"[Step 2 - Cylinder] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: Center of mass check ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Cylinder] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        print(f"[Step 2 - Cylinder] CoM X/Y symmetry {'PASS' if abs(com.x) < 0.1 and abs(com.y) < 0.1 else 'MISMATCH: not symmetric'}")
    
        # --- Debug: Bounding box min/max ---
        print(f"[Step 2 - Cylinder] Z range: [{bb2.zmin:.2f}, {bb2.zmax:.2f}] (expected [0.00, {total_height:.2f}])")
        print(f"[Step 2 - Cylinder] X range: [{bb2.xmin:.2f}, {bb2.xmax:.2f}] (expected [{-block_length/2:.2f}, {block_length/2:.2f}])")
        print(f"[Step 2 - Cylinder] Y range: [{bb2.ymin:.2f}, {bb2.ymax:.2f}] (expected [{-block_width/2:.2f}, {block_width/2:.2f}])")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_f.xlen - block_length) < TOL, \
            f"X length: expected {block_length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - block_width) < TOL, \
            f"Y width: expected {block_width}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - total_height) < TOL, \
            f"Z total height: expected {total_height}, got {bb_f.zlen:.4f}"
    
        # Z starts at 0 (base on XY plane)
        assert abs(bb_f.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb_f.zmin:.4f}"
        assert abs(bb_f.zmax - total_height) < TOL, \
            f"Z max: expected {total_height}, got {bb_f.zmax:.4f}"
    
        # X and Y centered at 0
        assert abs(bb_f.xmin - (-block_length / 2)) < TOL, \
            f"X min: expected {-block_length/2}, got {bb_f.xmin:.4f}"
        assert abs(bb_f.xmax - (block_length / 2)) < TOL, \
            f"X max: expected {block_length/2}, got {bb_f.xmax:.4f}"
        assert abs(bb_f.ymin - (-block_width / 2)) < TOL, \
            f"Y min: expected {-block_width/2}, got {bb_f.ymin:.4f}"
        assert abs(bb_f.ymax - (block_width / 2)) < TOL, \
            f"Y max: expected {block_width/2}, got {bb_f.ymax:.4f}"
    
        # Volume check (block + cylinder)
        vol_f = result.val().Volume()
        block_vol_f = block_length * block_width * block_height
        cyl_vol_f   = math.pi * (cyl_radius ** 2) * cyl_height
        expected_vol_f = block_vol_f + cyl_vol_f
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.005, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Cylindrical face: exactly 1 (the side of the cylinder)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 4 sides of block + bottom + annular ring on top of block + top of cylinder = 7
        assert result.faces("%Plane").size() == 7, \
            f"Planar faces: expected 7, got {result.faces('%Plane').size()}"
    
        # Total faces: 7 planar + 1 cylindrical = 8
        assert result.faces().size() == 8, \
            f"Total faces: expected 8, got {result.faces().size()}"
    
        # Cylinder diameter check: cylinder should be contained within block footprint
        assert cyl_radius * 2 <= block_length / 4 + TOL, \
            f"Cylinder diameter {cyl_radius*2} should be ~1/4 of block length {block_length}"
    
        # Center of mass should be on Z axis (x=0, y=0) due to symmetry
        com_f = cq.Shape.centerOfMass(result.val())
        assert abs(com_f.x) < 0.1, f"CoM X: expected ~0, got {com_f.x:.4f}"
        assert abs(com_f.y) < 0.1, f"CoM Y: expected ~0, got {com_f.y:.4f}"
    
        # Point inside block should be inside the solid
        assert result.val().isInside((0, 0, 10)), \
            "Point (0,0,10) should be inside the block"
        # Point inside cylinder should be inside the solid
        assert result.val().isInside((0, 0, 35)), \
            "Point (0,0,35) should be inside the cylinder"
        # Point outside should NOT be inside
        assert not result.val().isInside((50, 0, 10)), \
            "Point (50,0,10) should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681754/gpt_generated.stl')
