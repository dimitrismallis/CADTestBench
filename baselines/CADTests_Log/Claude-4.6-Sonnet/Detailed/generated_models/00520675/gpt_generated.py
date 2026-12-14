import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Create cylinder height=0.6, diameter=1.5 (radius=0.75) ---
        # CadQuery cylinder is centered at origin by default: z from -0.3 to 0.3
        result = cq.Workplane("XY").cylinder(0.6, 0.75)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * (0.75**2) * 0.6
        face_count = result.faces().size()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Cylinder] Expected bbox: x=1.5, y=1.5, z=0.6")
        print(f"[Step 1 - Cylinder] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Cylinder] Z range: zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - 1.5) < 0.01 and abs(bb.zlen - 0.6) < 0.01 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Shell the top face inward by 0.075 units ---
        # Select top face (>Z), then apply shell with negative thickness (inward)
        result = result.faces(">Z").shell(-0.075)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        # Expected volume: hollow cylinder shell
        # Outer radius = 0.75, inner radius = 0.75 - 0.075 = 0.675
        # Volume = pi * (0.75^2 - 0.675^2) * 0.6 + pi * 0.675^2 * 0.075 (bottom disk)
        outer_r = 0.75
        inner_r = 0.75 - 0.075
        wall_vol = math.pi * (outer_r**2 - inner_r**2) * 0.6
        bottom_vol = math.pi * inner_r**2 * 0.075
        expected_vol2 = wall_vol + bottom_vol
        print(f"[Step 2 - Shell] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Shell] Volume: {vol2:.4f}, Expected approx: {expected_vol2:.4f}")
        print(f"[Step 2 - Shell] Face count: {face_count2}")
        print(f"[Step 2 - Shell] Z range: zmin={bb2.zmin:.4f}, zmax={bb2.zmax:.4f}")
        print(f"[Step 2 - Shell] {'PASS' if abs(bb2.xlen - 1.5) < 0.01 and abs(bb2.zlen - 0.6) < 0.01 else 'MISMATCH: shell dimensions wrong'}")
    
        # --- Step 3: Translate so base is at z=0 ---
        # Currently centered: zmin=-0.3, zmax=0.3 → translate by +0.3 in Z
        result = result.translate((0, 0, 0.3))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        face_count3 = result.faces().size()
        print(f"[Step 3 - Translate] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Translate] Volume: {vol3:.4f}")
        print(f"[Step 3 - Translate] Z range: zmin={bb3.zmin:.4f}, zmax={bb3.zmax:.4f}")
        print(f"[Step 3 - Translate] Expected: zmin=0.0, zmax=0.6")
        print(f"[Step 3 - Translate] Face count: {face_count3}")
        print(f"[Step 3 - Translate] {'PASS' if abs(bb3.zmin) < 0.01 and abs(bb3.zmax - 0.6) < 0.01 else 'MISMATCH: translation wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - 1.5) < TOL, f"X extent: expected 1.5, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - 1.5) < TOL, f"Y extent: expected 1.5, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - 0.6) < TOL, f"Z extent: expected 0.6, got {bb_final.zlen:.4f}"
    
        # Base at z=0
        assert abs(bb_final.zmin) < TOL, f"Base Z: expected 0.0, got {bb_final.zmin:.4f}"
        assert abs(bb_final.zmax - 0.6) < TOL, f"Top Z: expected 0.6, got {bb_final.zmax:.4f}"
    
        # Volume check: shelled cylinder (open top)
        vol_final = result.val().Volume()
        outer_r = 0.75
        inner_r = 0.75 - 0.075
        # Wall: annular cylinder full height
        wall_vol = math.pi * (outer_r**2 - inner_r**2) * 0.6
        # Bottom cap: solid disk of inner radius, thickness 0.075
        bottom_vol = math.pi * inner_r**2 * 0.075
        expected_vol_final = wall_vol + bottom_vol
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.05, \
            f"Volume: expected ~{expected_vol_final:.4f}, got {vol_final:.4f}"
    
        # Cylindrical faces: outer wall + inner wall = 2 cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces: {cyl_faces}")
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces, got {cyl_faces}"
    
        # Center of mass should be near x=0, y=0 (symmetric)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.4f}"
        assert com.z > 0 and com.z < 0.6, f"Center of mass Z: expected between 0 and 0.6, got {com.z:.4f}"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] Volume: {vol_final:.4f}, Expected: {expected_vol_final:.4f}")
        print(f"[Final] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520675/gpt_generated.stl')
