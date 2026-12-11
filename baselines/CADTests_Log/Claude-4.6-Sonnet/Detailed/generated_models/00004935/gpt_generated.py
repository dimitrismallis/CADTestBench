import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_diameter = 1.5
        base_radius   = base_diameter / 2.0   # 0.75
        base_height   = 0.114796
    
        top_diameter  = 1.17857
        top_radius    = top_diameter / 2.0    # 0.589285
        top_height    = 0.306123
    
        # --- Step 1: Create the base (larger) cylinder ---
        # Centered at origin in XY, extruded upward in Z
        base_cyl = (
            cq.Workplane("XY")
            .circle(base_radius)
            .extrude(base_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = base_cyl.val().BoundingBox()
        vol1 = base_cyl.val().Volume()
        expected_vol1 = math.pi * base_radius**2 * base_height
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={base_diameter:.6f}, y={base_diameter:.6f}, z={base_height:.6f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Base Cylinder] Faces: {base_cyl.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Base Cylinder] {'PASS' if abs(bb1.xlen - base_diameter) < 0.001 and abs(bb1.zlen - base_height) < 0.001 else 'MISMATCH: base cylinder dimensions wrong'}")
    
        # --- Step 2: Create the top (smaller) cylinder ---
        # Start at Z=0, will be translated later
        top_cyl = (
            cq.Workplane("XY")
            .circle(top_radius)
            .extrude(top_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = top_cyl.val().BoundingBox()
        vol2 = top_cyl.val().Volume()
        expected_vol2 = math.pi * top_radius**2 * top_height
        print(f"[Step 2 - Top Cylinder] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Top Cylinder] Expected BBox: x={top_diameter:.6f}, y={top_diameter:.6f}, z={top_height:.6f}")
        print(f"[Step 2 - Top Cylinder] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Top Cylinder] Faces: {top_cyl.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 2 - Top Cylinder] {'PASS' if abs(bb2.xlen - top_diameter) < 0.001 and abs(bb2.zlen - top_height) < 0.001 else 'MISMATCH: top cylinder dimensions wrong'}")
    
        # --- Step 3: Translate the top cylinder upward by base_height ---
        top_cyl_translated = top_cyl.translate((0, 0, base_height))
    
        # --- Debug: Step 3 ---
        bb3 = top_cyl_translated.val().BoundingBox()
        expected_zmin = base_height
        expected_zmax = base_height + top_height
        print(f"[Step 3 - Top Cylinder Translated] BoundingBox: zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        print(f"[Step 3 - Top Cylinder Translated] Expected: zmin={expected_zmin:.6f}, zmax={expected_zmax:.6f}")
        print(f"[Step 3 - Top Cylinder Translated] x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Top Cylinder Translated] {'PASS' if abs(bb3.zmin - expected_zmin) < 0.001 and abs(bb3.zmax - expected_zmax) < 0.001 else 'MISMATCH: translation wrong'}")
    
        # --- Step 4: Union the two cylinders ---
        result = base_cyl.union(top_cyl_translated)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_vol4 = expected_vol1 + expected_vol2
        total_height = base_height + top_height
        print(f"[Step 4 - Union] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Union] Expected BBox: x={base_diameter:.6f}, y={base_diameter:.6f}, z={total_height:.6f}")
        print(f"[Step 4 - Union] Volume: {vol4:.6f}, Expected: {expected_vol4:.6f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        print(f"[Step 4 - Union] zmin={bb4.zmin:.6f}, zmax={bb4.zmax:.6f}")
        print(f"[Step 4 - Union] {'PASS' if abs(bb4.xlen - base_diameter) < 0.001 and abs(bb4.zlen - total_height) < 0.001 else 'MISMATCH: union dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        total_height = base_height + top_height
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base_diameter) < TOL, \
            f"Overall X (diameter): expected {base_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - base_diameter) < TOL, \
            f"Overall Y (diameter): expected {base_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - total_height) < TOL, \
            f"Overall Z (total height): expected {total_height}, got {bb.zlen}"
    
        # Z extents
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - total_height) < TOL, \
            f"Z max: expected {total_height}, got {bb.zmax}"
    
        # Volume check: sum of both cylinders (no overlap since top is smaller and sits on top)
        vol = result.val().Volume()
        expected_vol = math.pi * base_radius**2 * base_height + math.pi * top_radius**2 * top_height
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {vol:.6f}"
    
        # Cylindrical faces: 2 (one for base, one for top)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # The base cylinder is wider — check that the base diameter is larger than top
        assert base_diameter > top_diameter, \
            f"Base diameter {base_diameter} should be > top diameter {top_diameter}"
    
        # Center of mass should be on the Z axis (x=0, y=0)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        # The top cylinder's top face should be at total_height
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - total_height) < TOL, \
            f"Top face Z center: expected {total_height}, got {top_face_z}"
    
        # The bottom face should be at z=0
        bot_face_z = result.faces("<Z").val().Center().z
        assert abs(bot_face_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.0, got {bot_face_z}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00004935/gpt_generated.stl')
