import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        height = 0.09494
        outer_diameter = 1.5
        outer_radius = outer_diameter / 2.0   # 0.75
        hole_diameter = 0.93038
        hole_radius = hole_diameter / 2.0     # 0.46519
    
        # --- Step 1: Create the outer cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Outer Cylinder] Expected: x={outer_diameter:.5f}, y={outer_diameter:.5f}, z={height:.5f}")
        vol_solid_cyl = math.pi * outer_radius**2 * height
        print(f"[Step 1 - Outer Cylinder] Volume: {result.val().Volume():.6f} (expected: {vol_solid_cyl:.6f})")
        face_count = result.faces().size()
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count} (expected: 3 for a cylinder: top, bottom, side)")
        x_ok = abs(bb.xlen - outer_diameter) < 0.001
        y_ok = abs(bb.ylen - outer_diameter) < 0.001
        z_ok = abs(bb.zlen - height) < 0.001
        vol_ok = abs(result.val().Volume() - vol_solid_cyl) / vol_solid_cyl < 0.01
        print(f"[Step 1 - Outer Cylinder] {'PASS' if x_ok and y_ok and z_ok and vol_ok else 'MISMATCH: check dimensions/volume'}")
    
        # --- Step 2: Create the central hole through the cylinder ---
        result = result.faces(">Z").workplane().hole(hole_diameter)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Central Hole] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Central Hole] Expected: x={outer_diameter:.5f}, y={outer_diameter:.5f}, z={height:.5f}")
        vol_hole = math.pi * hole_radius**2 * height
        vol_ring = vol_solid_cyl - vol_hole
        print(f"[Step 2 - Central Hole] Volume: {result.val().Volume():.6f} (expected: {vol_ring:.6f})")
        face_count2 = result.faces().size()
        print(f"[Step 2 - Central Hole] Face count: {face_count2} (expected: 4: top, bottom, outer side, inner side)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Central Hole] Cylindrical faces: {cyl_faces} (expected: 2: outer and inner)")
        x_ok2 = abs(bb2.xlen - outer_diameter) < 0.001
        y_ok2 = abs(bb2.ylen - outer_diameter) < 0.001
        z_ok2 = abs(bb2.zlen - height) < 0.001
        vol_ok2 = abs(result.val().Volume() - vol_ring) / vol_ring < 0.01
        print(f"[Step 2 - Central Hole] {'PASS' if x_ok2 and y_ok2 and z_ok2 and vol_ok2 else 'MISMATCH: check dimensions/volume'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - outer_diameter) < TOL, \
            f"X dimension: expected {outer_diameter}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - outer_diameter) < TOL, \
            f"Y dimension: expected {outer_diameter}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z dimension (height): expected {height}, got {bb_final.zlen}"
    
        # Volume check
        vol_solid_cyl_final = math.pi * outer_radius**2 * height
        vol_hole_final = math.pi * hole_radius**2 * height
        expected_vol = vol_solid_cyl_final - vol_hole_final
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 4 faces (top annular, bottom annular, outer cylinder, inner cylinder)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (outer and inner)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 2 (top and bottom annular rings)
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Center of mass should be at origin (symmetric)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected ~0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected ~0, got {center.y}"
        assert abs(center.z) < TOL, f"Center Z: expected ~0, got {center.z}"
    
        # Verify hole exists: point at center should be outside the solid
        center_point = (0.0, 0.0, 0.0)
        assert not result.val().isInside(center_point), \
            "Center point should be outside the solid (hole exists)"
    
        # Verify outer wall exists: point at outer radius midpoint should be inside
        outer_point = (outer_radius * 0.9, 0.0, 0.0)
        assert result.val().isInside(outer_point), \
            f"Point at outer wall {outer_point} should be inside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00003801/gpt_generated.stl')
