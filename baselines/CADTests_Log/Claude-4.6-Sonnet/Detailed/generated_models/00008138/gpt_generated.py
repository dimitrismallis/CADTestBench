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
        outer_diameter = 0.07812
        inner_diameter = 0.046741
        outer_radius = outer_diameter / 2.0   # 0.03906
        inner_radius = inner_diameter / 2.0   # 0.0233705
        z_translation = height / 2.0          # 0.375
    
        # --- Step 1: Create outer solid cylinder ---
        outer_cyl = (
            cq.Workplane("XY")
            .cylinder(height, outer_radius)
        )
    
        # --- Debug: Step 1 ---
        bb1 = outer_cyl.val().BoundingBox()
        vol1 = outer_cyl.val().Volume()
        expected_vol1 = math.pi * outer_radius**2 * height
        face_count1 = outer_cyl.faces().size()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={outer_diameter:.6f}, y={outer_diameter:.6f}, z={height:.6f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol1:.8f}, Expected: {expected_vol1:.8f}")
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count1} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb1.zlen - height) < 0.001 and abs(bb1.xlen - outer_diameter) < 0.001 else 'MISMATCH: outer cylinder dimensions wrong'}")
    
        # --- Step 2: Cut inner cylinder to create hollow ---
        hollow_cyl = (
            outer_cyl
            .faces(">Z").workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = hollow_cyl.val().BoundingBox()
        vol2 = hollow_cyl.val().Volume()
        expected_vol2 = math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count2 = hollow_cyl.faces().size()
        cyl_faces2 = hollow_cyl.faces("%Cylinder").size()
        print(f"[Step 2 - Hollow Cylinder] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hollow Cylinder] Volume: {vol2:.8f}, Expected: {expected_vol2:.8f}")
        print(f"[Step 2 - Hollow Cylinder] Face count: {face_count2} (expected 4: top annulus, bottom annulus, outer curved, inner curved)")
        print(f"[Step 2 - Hollow Cylinder] Cylindrical faces: {cyl_faces2} (expected 2: outer + inner)")
        print(f"[Step 2 - Hollow Cylinder] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Hollow Cylinder] Face count {'PASS' if face_count2 == 4 else 'MISMATCH: face count wrong'}")
    
        # --- Step 3: Translate along Z by half height ---
        result = hollow_cyl.translate((0, 0, z_translation))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        face_count3 = result.faces().size()
        print(f"[Step 3 - Translated] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Translated] BBox Z range: zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        print(f"[Step 3 - Translated] Expected Z range: zmin={0.0:.6f}, zmax={height:.6f}")
        print(f"[Step 3 - Translated] Volume: {vol3:.8f}, Expected: {expected_vol2:.8f}")
        print(f"[Step 3 - Translated] Face count: {face_count3}")
        print(f"[Step 3 - Translated] Z position {'PASS' if abs(bb3.zmin) < 0.001 and abs(bb3.zmax - height) < 0.001 else 'MISMATCH: Z translation wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        TOL_VOL = 0.01  # 1% tolerance
    
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
    
        # Bounding box checks
        assert abs(bb.xlen - outer_diameter) < TOL, \
            f"X extent: expected {outer_diameter:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - outer_diameter) < TOL, \
            f"Y extent: expected {outer_diameter:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z extent (height): expected {height:.6f}, got {bb.zlen:.6f}"
    
        # Z position: translated by half height, so zmin~0, zmax~height
        assert abs(bb.zmin) < TOL, \
            f"Z min: expected ~0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - height) < TOL, \
            f"Z max: expected {height:.6f}, got {bb.zmax:.6f}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < TOL_VOL, \
            f"Volume: expected {expected_vol:.8f}, got {vol:.8f}"
    
        # Face count: hollow cylinder has 4 faces (top annulus, bottom annulus, outer curved, inner curved)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (outer and inner)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical face count: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 2 (top and bottom annuli)
        assert result.faces("%Plane").size() == 2, \
            f"Planar face count: expected 2, got {result.faces('%Plane').size()}"
    
        # Center of mass should be at Z = height/2 + z_translation = height (since we translated by height/2)
        # Actually: original cylinder centered at Z=0 (from -height/2 to +height/2),
        # after translate by height/2, center is at Z = height/2
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
        assert abs(com.x) < TOL, f"CoM X: expected ~0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"CoM Y: expected ~0, got {com.y:.6f}"
        assert abs(com.z - height / 2.0) < TOL, \
            f"CoM Z: expected {height/2.0:.6f}, got {com.z:.6f}"
    
        # Check that a point inside the wall is inside the solid
        mid_r = (outer_radius + inner_radius) / 2.0  # midpoint of wall
        mid_z = height / 2.0
        assert result.val().isInside((mid_r, 0, mid_z)), \
            f"Point in wall ({mid_r:.6f}, 0, {mid_z:.6f}) should be inside solid"
    
        # Check that a point in the hollow (inner bore) is NOT inside the solid
        bore_r = inner_radius / 2.0  # well inside the bore
        assert not result.val().isInside((bore_r, 0, mid_z)), \
            f"Point in bore ({bore_r:.6f}, 0, {mid_z:.6f}) should NOT be inside solid"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00008138/gpt_generated.stl')
