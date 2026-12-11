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
        cyl_diameter = 0.988192
        cyl_radius   = cyl_diameter / 2.0   # 0.494096
        cyl_height   = 0.75
        oct_diameter = 0.79436              # circumscribed circle diameter for octagon
        oct_radius   = oct_diameter / 2.0  # 0.39718
    
        # --- Step 1: Create the cylinder ---
        # Draw a circle of diameter cyl_diameter on XY plane, extrude to cyl_height
        result = (
            cq.Workplane("XY")
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_cyl = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={cyl_diameter:.6f}, y={cyl_diameter:.6f}, z={cyl_height:.6f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.6f}, Expected: {expected_vol_cyl:.6f}")
        print(f"[Step 1 - Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Cylinder] BBox X: {'PASS' if abs(bb.xlen - cyl_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] BBox Y: {'PASS' if abs(bb.ylen - cyl_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] BBox Z: {'PASS' if abs(bb.zlen - cyl_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] Volume: {'PASS' if abs(vol - expected_vol_cyl) / expected_vol_cyl < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] Faces: {'PASS' if face_count == 3 else 'MISMATCH'}")
    
        # --- Step 2: Create the octagonal hole ---
        # Use polygon(8, oct_diameter) on the top face, then cut through all
        result = (
            result
            .faces(">Z")
            .workplane()
            .polygon(8, oct_diameter)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
    
        # Octagon area: A = 2 * sqrt(2) * R^2 where R is circumradius
        oct_area = 2.0 * math.sqrt(2) * oct_radius**2
        oct_hole_vol = oct_area * cyl_height
        expected_vol_final = expected_vol_cyl - oct_hole_vol
    
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        planar_faces = result.faces("%Plane").size()
    
        print(f"\n[Step 2 - Octagonal Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Octagonal Hole] Expected BBox: x={cyl_diameter:.6f}, y={cyl_diameter:.6f}, z={cyl_height:.6f}")
        print(f"[Step 2 - Octagonal Hole] Volume: {vol2:.6f}, Expected: {expected_vol_final:.6f}")
        print(f"[Step 2 - Octagonal Hole] Octagon area: {oct_area:.6f}, Hole volume: {oct_hole_vol:.6f}")
        print(f"[Step 2 - Octagonal Hole] Total face count: {face_count2}")
        print(f"[Step 2 - Octagonal Hole] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 2 - Octagonal Hole] Planar faces: {planar_faces} (expected 2 top/bottom rings + 8 octagon sides = 10)")
        print(f"[Step 2 - Octagonal Hole] BBox X: {'PASS' if abs(bb2.xlen - cyl_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Octagonal Hole] BBox Y: {'PASS' if abs(bb2.ylen - cyl_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Octagonal Hole] BBox Z: {'PASS' if abs(bb2.zlen - cyl_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Octagonal Hole] Volume: {'PASS' if abs(vol2 - expected_vol_final) / expected_vol_final < 0.05 else 'MISMATCH'}")
    
        # Check that the octagon hole goes through by probing center point
        center_inside = result.val().isInside((0, 0, cyl_height / 2.0))
        print(f"[Step 2 - Octagonal Hole] Center point inside solid: {center_inside} (expected False - it's a hole)")
    
        # Check a point on the cylinder wall is inside
        wall_point_inside = result.val().isInside((cyl_radius * 0.95, 0, cyl_height / 2.0))
        print(f"[Step 2 - Octagonal Hole] Wall point inside solid: {wall_point_inside} (expected True)")
    
        # --- Final object verification ---
        TOL = 0.001
        TOL_VOL = 0.05  # 5% tolerance for volume
    
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"BBox X: expected {cyl_diameter:.6f}, got {bb_final.xlen:.6f}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"BBox Y: expected {cyl_diameter:.6f}, got {bb_final.ylen:.6f}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"BBox Z: expected {cyl_height:.6f}, got {bb_final.zlen:.6f}"
    
        # Volume check
        oct_area_check = 2.0 * math.sqrt(2) * oct_radius**2
        expected_vol_check = math.pi * cyl_radius**2 * cyl_height - oct_area_check * cyl_height
        assert abs(vol_final - expected_vol_check) / expected_vol_check < TOL_VOL, \
            f"Volume: expected ~{expected_vol_check:.6f}, got {vol_final:.6f}"
    
        # Face count: 1 cylindrical outer + 2 annular planar (top/bottom) + 8 octagon walls = 11
        total_faces = result.faces().size()
        assert total_faces == 11, \
            f"Total faces: expected 11, got {total_faces}"
    
        # Cylindrical face count (outer cylinder wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Planar face count: 2 annular rings (top/bottom) + 8 octagon side walls = 10
        assert result.faces("%Plane").size() == 10, \
            f"Planar faces: expected 10, got {result.faces('%Plane').size()}"
    
        # The center of the cylinder (inside the octagonal hole) should NOT be inside the solid
        assert not result.val().isInside((0, 0, cyl_height / 2.0)), \
            "Center point should be inside the octagonal hole (not solid material)"
    
        # A point on the outer cylinder wall should be inside the solid
        assert result.val().isInside((cyl_radius * 0.95, 0, cyl_height / 2.0)), \
            "Point on cylinder wall should be inside the solid"
    
        # Bounding box center should be at origin (centered model)
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"BBox center X: expected 0, got {center.x:.6f}"
        assert abs(center.y) < TOL, f"BBox center Y: expected 0, got {center.y:.6f}"
        assert abs(center.z - cyl_height / 2.0) < TOL, \
            f"BBox center Z: expected {cyl_height/2.0:.6f}, got {center.z:.6f}"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997536/gpt_generated.stl')
