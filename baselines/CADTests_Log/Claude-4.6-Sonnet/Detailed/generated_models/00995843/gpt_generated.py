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
        base_diameter = 0.567213
        base_radius   = base_diameter / 2.0   # 0.2836065
        base_height   = 0.5625
    
        top_diameter  = 0.266022
        top_radius    = top_diameter / 2.0    # 0.133011
        top_height    = 0.1875
    
        total_height  = base_height + top_height  # 0.75
    
        # --- Step 1: Base cylinder ---
        result = (
            cq.Workplane("XY")
            .circle(base_radius)
            .extrude(base_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = math.pi * base_radius**2 * base_height
        face_count1 = result.faces().size()
        cyl_faces1  = result.faces("%Cylinder").size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base Cylinder] Expected bbox: x={base_diameter:.6f}, y={base_diameter:.6f}, z={base_height:.6f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count1} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Base Cylinder] Cylindrical faces: {cyl_faces1} (expected 1)")
        print(f"[Step 1 - Base Cylinder] BBox X: {'PASS' if abs(bb1.xlen - base_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Cylinder] BBox Y: {'PASS' if abs(bb1.ylen - base_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Cylinder] BBox Z: {'PASS' if abs(bb1.zlen - base_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Cylinder] Volume: {'PASS' if abs(vol1 - expected_vol1) / expected_vol1 < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Top (smaller) cylinder on top face ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(top_radius)
            .extrude(top_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = expected_vol1 + math.pi * top_radius**2 * top_height
        face_count2 = result.faces().size()
        cyl_faces2  = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Top Cylinder] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Top Cylinder] Expected bbox: x={base_diameter:.6f}, y={base_diameter:.6f}, z={total_height:.6f}")
        print(f"[Step 2 - Top Cylinder] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Top Cylinder] Face count: {face_count2} (expected 5: base bottom, base side, annular ring, top side, top cap)")
        print(f"[Step 2 - Top Cylinder] Cylindrical faces: {cyl_faces2} (expected 2)")
        print(f"[Step 2 - Top Cylinder] BBox X: {'PASS' if abs(bb2.xlen - base_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Top Cylinder] BBox Y: {'PASS' if abs(bb2.ylen - base_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Top Cylinder] BBox Z: {'PASS' if abs(bb2.zlen - total_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Top Cylinder] Volume: {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Top Cylinder] Cyl faces: {'PASS' if cyl_faces2 == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb.xlen - base_diameter) < TOL, \
            f"BBox X: expected {base_diameter:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - base_diameter) < TOL, \
            f"BBox Y: expected {base_diameter:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - total_height) < TOL, \
            f"BBox Z: expected {total_height:.6f}, got {bb.zlen:.6f}"
    
        # Volume check
        expected_vol_final = math.pi * base_radius**2 * base_height + math.pi * top_radius**2 * top_height
        assert abs(vol - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected {expected_vol_final:.6f}, got {vol:.6f}"
    
        # Face count: bottom flat + base cylinder side + annular ring + top cylinder side + top flat = 5
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (base side + top side)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Bottom face at z=0
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Bottom z: expected 0.0, got {bb.zmin:.6f}"
    
        # Top face at z=total_height
        assert abs(bb.zmax - total_height) < TOL, \
            f"Top z: expected {total_height:.6f}, got {bb.zmax:.6f}"
    
        # Center of mass should be on Z axis (x=0, y=0)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0.0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0.0, got {com.y:.6f}"
    
        # The top cylinder is smaller — check a point inside base but outside top cylinder
        # At z = base_height + top_height/2 (midpoint of top cylinder), radius = top_radius - small delta
        inside_top = result.val().isInside((0.0, 0.0, base_height + top_height / 2.0))
        assert inside_top, "Center of top cylinder should be inside the solid"
    
        # A point at the base radius but above base_height should be outside (in the annular gap)
        outside_top = result.val().isInside((base_radius * 0.9, 0.0, base_height + top_height / 2.0))
        assert not outside_top, \
            f"Point at base_radius*0.9 above base should be outside top cylinder"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00995843/gpt_generated.stl')
