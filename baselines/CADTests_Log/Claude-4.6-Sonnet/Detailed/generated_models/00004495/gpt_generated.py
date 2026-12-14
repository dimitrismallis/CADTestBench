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
        height = 0.75
        outer_diameter = 0.85714
        inner_diameter = 0.535714
        outer_radius = outer_diameter / 2.0   # 0.42857
        inner_radius = inner_diameter / 2.0   # 0.267857
        wall_thickness = outer_radius - inner_radius  # ~0.160713
    
        print(f"[Params] height={height}, outer_dia={outer_diameter}, inner_dia={inner_diameter}")
        print(f"[Params] outer_radius={outer_radius:.6f}, inner_radius={inner_radius:.6f}")
        print(f"[Params] wall_thickness={wall_thickness:.6f}")
    
        # --- Step 1: Create outer solid cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * outer_radius**2 * height
        face_count = result.faces().size()
        print(f"\n[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={outer_diameter:.5f}, y={outer_diameter:.5f}, z={height:.5f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Outer Cylinder] BBox X: {'PASS' if abs(bb.xlen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] BBox Y: {'PASS' if abs(bb.ylen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] BBox Z: {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Volume: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Faces: {'PASS' if face_count == 3 else 'MISMATCH'}")
    
        # --- Step 2: Cut inner hole to make hollow cylinder ---
        result = result.faces(">Z").workplane().hole(inner_diameter)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Hollow Cylinder] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Hollow Cylinder] Expected BBox: x={outer_diameter:.5f}, y={outer_diameter:.5f}, z={height:.5f}")
        print(f"[Step 2 - Hollow Cylinder] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Hollow Cylinder] Face count: {face_count2} (expected 4: top annulus, bottom annulus, outer curved, inner curved)")
        print(f"[Step 2 - Hollow Cylinder] Cylindrical faces: {cyl_faces} (expected 2: outer + inner)")
        print(f"[Step 2 - Hollow Cylinder] BBox X: {'PASS' if abs(bb2.xlen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] BBox Y: {'PASS' if abs(bb2.ylen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] BBox Z: {'PASS' if abs(bb2.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Volume: {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Faces: {'PASS' if face_count2 == 4 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow Cylinder] Cyl faces: {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        expected_vol_final = math.pi * (outer_radius**2 - inner_radius**2) * height
    
        # Bounding box checks
        assert abs(bb_final.xlen - outer_diameter) < TOL, \
            f"BBox X: expected {outer_diameter:.5f}, got {bb_final.xlen:.5f}"
        assert abs(bb_final.ylen - outer_diameter) < TOL, \
            f"BBox Y: expected {outer_diameter:.5f}, got {bb_final.ylen:.5f}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"BBox Z: expected {height:.5f}, got {bb_final.zlen:.5f}"
    
        # Volume check (within 1%)
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Face count: 4 faces (top annulus, bottom annulus, outer cylinder, inner cylinder)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (outer and inner curved surfaces)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 2 (top and bottom annuli)
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Center of mass should be at origin (symmetric cylinder)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.6f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.6f}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z:.6f}"
    
        # Verify hole exists: a point at the center of the cylinder (inside the hole) should NOT be inside the solid
        center_point = (0.0, 0.0, 0.0)
        assert not result.val().isInside(center_point), \
            "Center point should be inside the hole (not inside the solid)"
    
        # Verify a point in the wall IS inside the solid
        mid_radius = (outer_radius + inner_radius) / 2.0
        wall_point = (mid_radius, 0.0, 0.0)
        assert result.val().isInside(wall_point), \
            f"Wall point {wall_point} should be inside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00004495/gpt_generated.stl')
