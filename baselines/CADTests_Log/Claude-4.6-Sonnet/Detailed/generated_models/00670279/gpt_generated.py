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
        outer_diameter = 1.5
        outer_radius = outer_diameter / 2.0          # 0.75
        reduction = 0.013033                          # reduction from each side
        inner_diameter = outer_diameter - 2 * reduction  # 1.5 - 0.026066 = 1.473934
        inner_radius = inner_diameter / 2.0          # 0.736967
        height = 0.26068                             # extrusion height along Y-axis
    
        print(f"[Params] outer_radius={outer_radius:.6f}, inner_radius={inner_radius:.6f}")
        print(f"[Params] inner_diameter={inner_diameter:.6f}, height={height:.6f}")
        print(f"[Params] wall_thickness={outer_radius - inner_radius:.6f}")
    
        # --- Step 1: Create annulus profile on XZ plane ---
        # We work on the XZ plane so that extrusion goes along Y-axis
        # Outer circle minus inner circle = ring profile
        result = (
            cq.Workplane("XZ")
            .circle(outer_radius)       # outer circle
            .circle(inner_radius)       # inner circle (creates a hole when extruded)
            .extrude(height)            # extrude along Y-axis
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Ring] BoundingBox: xmin={bb.xmin:.5f}, xmax={bb.xmax:.5f}")
        print(f"[Step 1 - Ring] BoundingBox: ymin={bb.ymin:.5f}, ymax={bb.ymax:.5f}")
        print(f"[Step 1 - Ring] BoundingBox: zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f}")
        print(f"[Step 1 - Ring] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Ring] Expected: x~{outer_diameter:.5f}, y~{height:.5f}, z~{outer_diameter:.5f}")
    
        # Volume of annular ring = pi * (R^2 - r^2) * h
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol = result.val().Volume()
        print(f"[Step 1 - Ring] Volume: {actual_vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Ring] Volume PASS/MISMATCH: {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # Face count: outer cylinder + inner cylinder + 2 flat annular faces = 4
        face_count = result.faces().size()
        print(f"[Step 1 - Ring] Face count: {face_count} (expected 4)")
        print(f"[Step 1 - Ring] Face count {'PASS' if face_count == 4 else 'MISMATCH'}")
    
        # Cylindrical faces (outer + inner = 2)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Ring] Cylindrical faces: {cyl_faces} (expected 2)")
        print(f"[Step 1 - Ring] Cyl faces {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        # Planar faces (top + bottom annular = 2)
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 1 - Ring] Planar faces: {planar_faces} (expected 2)")
        print(f"[Step 1 - Ring] Planar faces {'PASS' if planar_faces == 2 else 'MISMATCH'}")
    
        # Check bounding box dimensions
        print(f"[Step 1 - Ring] X extent {'PASS' if abs(bb.xlen - outer_diameter) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Ring] Y extent {'PASS' if abs(bb.ylen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Ring] Z extent {'PASS' if abs(bb.zlen - outer_diameter) < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Verify the hole exists by checking center is hollow ---
        # Determine actual Y mid from bounding box
        y_mid = (bb.ymin + bb.ymax) / 2.0
        print(f"[Step 2] y_mid={y_mid:.5f}")
    
        # The center of the ring at mid-height should be empty (inside the hole)
        center_point = (0, y_mid, 0)
        is_inside_solid = result.val().isInside(center_point)
        print(f"[Step 2 - Hole check] Center point {center_point} isInside solid: {is_inside_solid} (expected False - should be hollow)")
        print(f"[Step 2 - Hole check] {'PASS' if not is_inside_solid else 'MISMATCH - center should be hollow'}")
    
        # A point on the ring material: use outer_radius * 0.99 to stay clearly inside
        # Place it along X axis at mid-height
        test_radius = outer_radius * 0.99  # just inside outer wall
        material_point_x = (test_radius, y_mid, 0)
        is_material_inside_x = result.val().isInside(material_point_x)
        print(f"[Step 2 - Material check X] Point {material_point_x} isInside: {is_material_inside_x} (expected True)")
        print(f"[Step 2 - Material check X] {'PASS' if is_material_inside_x else 'MISMATCH'}")
    
        # Also test along Z axis
        material_point_z = (0, y_mid, test_radius)
        is_material_inside_z = result.val().isInside(material_point_z)
        print(f"[Step 2 - Material check Z] Point {material_point_z} isInside: {is_material_inside_z} (expected True)")
        print(f"[Step 2 - Material check Z] {'PASS' if is_material_inside_z else 'MISMATCH'}")
    
        # Check that a point just outside outer radius is NOT inside
        outside_point = (outer_radius * 1.01, y_mid, 0)
        is_outside = result.val().isInside(outside_point)
        print(f"[Step 2 - Outside check] Point {outside_point} isInside: {is_outside} (expected False)")
        print(f"[Step 2 - Outside check] {'PASS' if not is_outside else 'MISMATCH'}")
    
        # Check that a point just inside inner radius is NOT inside (it's in the hole)
        hole_point = (inner_radius * 0.99, y_mid, 0)
        is_in_hole = result.val().isInside(hole_point)
        print(f"[Step 2 - Hole interior check] Point {hole_point} isInside: {is_in_hole} (expected False - in hole)")
        print(f"[Step 2 - Hole interior check] {'PASS' if not is_in_hole else 'MISMATCH'}")
    
        # --- Step 3: Check circular edges ---
        circ_edges = result.edges("%Circle").size()
        print(f"[Step 3 - Circular edges] Count: {circ_edges} (expected 4: top outer, top inner, bottom outer, bottom inner)")
        print(f"[Step 3 - Circular edges] {'PASS' if circ_edges == 4 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_diameter) < TOL, \
            f"X extent: expected {outer_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, \
            f"Y extent (extrusion): expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - outer_diameter) < TOL, \
            f"Z extent: expected {outer_diameter}, got {bb.zlen}"
    
        # Volume check (within 1%)
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count check
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces (outer wall + inner wall)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Planar faces (top + bottom annular faces)
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Circular edges (4: top outer, top inner, bottom outer, bottom inner)
        assert result.edges("%Circle").size() == 4, \
            f"Circular edges: expected 4, got {result.edges('%Circle').size()}"
    
        # Hollow center check
        y_mid = (bb.ymin + bb.ymax) / 2.0
        assert not result.val().isInside((0, y_mid, 0)), \
            "Center of ring should be hollow (not inside solid)"
    
        # Material ring check: point just inside outer wall along X
        test_radius = outer_radius * 0.99
        assert result.val().isInside((test_radius, y_mid, 0)), \
            f"Point at radius {test_radius} (just inside outer wall) should be inside solid"
    
        # Point just inside inner radius should NOT be inside (it's in the hole)
        hole_test_radius = inner_radius * 0.99
        assert not result.val().isInside((hole_test_radius, y_mid, 0)), \
            f"Point at radius {hole_test_radius} (inside hole) should NOT be inside solid"
    
        # Point outside outer radius should NOT be inside
        assert not result.val().isInside((outer_radius * 1.01, y_mid, 0)), \
            f"Point outside outer radius should NOT be inside solid"
    
        # Symmetry: center of bounding box should be at origin in X and Z
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Ring not centered in X: center.x={center.x}"
        assert abs(center.z) < TOL, f"Ring not centered in Z: center.z={center.z}"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670279/gpt_generated.stl')
