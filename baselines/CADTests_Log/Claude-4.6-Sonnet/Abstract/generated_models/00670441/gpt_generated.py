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
        diameter = 40.0   # circumscribed circle diameter (vertex-to-vertex)
        radius   = diameter / 2.0
        height   = 20.0
        n_sides  = 8
    
        # --- Step 1: Create regular octagon profile and extrude ---
        # CadQuery's polygon(nSides, diameter) creates a regular polygon
        # inscribed in a circle of the given diameter (vertex-to-vertex)
        result = (
            cq.Workplane("XY")
            .polygon(n_sides, diameter)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Octagon Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
    
        # For a regular octagon inscribed in circle of radius r:
        # The flat-to-flat distance = 2 * r * cos(π/8)
        flat_to_flat = 2 * radius * math.cos(math.pi / 8)
        print(f"[Step 1 - Octagon Extrude] Expected flat-to-flat: {flat_to_flat:.4f}")
        print(f"[Step 1 - Octagon Extrude] Expected vertex-to-vertex (diameter): {diameter:.4f}")
    
        # BoundingBox x and y should equal the vertex-to-vertex diameter
        # (since vertices lie on the circumscribed circle)
        # Actually for a polygon aligned with a flat edge at top/bottom,
        # the bounding box may differ. Let's check both x and y.
        print(f"[Step 1 - Octagon Extrude] BBox xlen={bb.xlen:.4f}, ylen={bb.ylen:.4f} (expected ~{diameter:.4f})")
        print(f"[Step 1 - Octagon Extrude] BBox zlen={bb.zlen:.4f} (expected {height:.4f})")
    
        # Volume of regular octagon: A = 2*(1+sqrt(2))*s^2 where s = side length
        # side length s = 2 * r * sin(π/8)
        s = 2 * radius * math.sin(math.pi / 8)
        area_octagon = 2 * (1 + math.sqrt(2)) * s**2
        expected_volume = area_octagon * height
        actual_volume = result.val().Volume()
        print(f"[Step 1 - Octagon Extrude] Side length s={s:.4f}")
        print(f"[Step 1 - Octagon Extrude] Octagon area={area_octagon:.4f}")
        print(f"[Step 1 - Octagon Extrude] Volume: actual={actual_volume:.4f}, expected={expected_volume:.4f}")
        print(f"[Step 1 - Octagon Extrude] Volume {'PASS' if abs(actual_volume - expected_volume) / expected_volume < 0.01 else 'MISMATCH'}")
    
        # Face counts: 8 rectangular side faces + 2 flat end faces (top + bottom) = 10
        face_count = result.faces().size()
        print(f"[Step 1 - Octagon Extrude] Face count: {face_count} (expected 10)")
        print(f"[Step 1 - Octagon Extrude] Face count {'PASS' if face_count == 10 else 'MISMATCH'}")
    
        # Edge counts: 8 top + 8 bottom + 8 vertical = 24
        edge_count = result.edges().size()
        print(f"[Step 1 - Octagon Extrude] Edge count: {edge_count} (expected 24)")
        print(f"[Step 1 - Octagon Extrude] Edge count {'PASS' if edge_count == 24 else 'MISMATCH'}")
    
        # Vertex counts: 8 top + 8 bottom = 16
        vertex_count = result.vertices().size()
        print(f"[Step 1 - Octagon Extrude] Vertex count: {vertex_count} (expected 16)")
        print(f"[Step 1 - Octagon Extrude] Vertex count {'PASS' if vertex_count == 16 else 'MISMATCH'}")
    
        # No cylindrical faces
        cyl_face_count = result.faces("%Cylinder").size()
        print(f"[Step 1 - Octagon Extrude] Cylindrical faces: {cyl_face_count} (expected 0)")
        print(f"[Step 1 - Octagon Extrude] Cylindrical faces {'PASS' if cyl_face_count == 0 else 'MISMATCH'}")
    
        # All faces should be planar
        plane_face_count = result.faces("%Plane").size()
        print(f"[Step 1 - Octagon Extrude] Planar faces: {plane_face_count} (expected 10)")
        print(f"[Step 1 - Octagon Extrude] Planar faces {'PASS' if plane_face_count == 10 else 'MISMATCH'}")
    
        # Top face at max Z
        top_face_z = result.faces(">Z").val().Center().z
        print(f"[Step 1 - Octagon Extrude] Top face center Z: {top_face_z:.4f} (expected {height:.4f})")
        print(f"[Step 1 - Octagon Extrude] Top face Z {'PASS' if abs(top_face_z - height) < 0.01 else 'MISMATCH'}")
    
        # Bottom face at min Z
        bot_face_z = result.faces("<Z").val().Center().z
        print(f"[Step 1 - Octagon Extrude] Bottom face center Z: {bot_face_z:.4f} (expected 0.0)")
        print(f"[Step 1 - Octagon Extrude] Bottom face Z {'PASS' if abs(bot_face_z - 0.0) < 0.01 else 'MISMATCH'}")
    
        # Center of mass should be at (0, 0, height/2)
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Octagon Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 1 - Octagon Extrude] CoM {'PASS' if abs(com.x) < 0.01 and abs(com.y) < 0.01 and abs(com.z - height/2) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box Z height
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen}"
    
        # Bounding box Z extents (base at 0, top at height)
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, \
            f"Z max: expected {height}, got {bb.zmax}"
    
        # Bounding box X and Y should equal the circumscribed diameter
        # (vertices touch the circle of given diameter)
        assert abs(bb.xlen - diameter) < TOL, \
            f"BBox X: expected {diameter}, got {bb.xlen}"
        assert abs(bb.ylen - diameter) < TOL, \
            f"BBox Y: expected {diameter}, got {bb.ylen}"
    
        # Volume
        s = 2 * radius * math.sin(math.pi / 8)
        area_octagon = 2 * (1 + math.sqrt(2)) * s**2
        expected_volume = area_octagon * height
        actual_volume = result.val().Volume()
        assert abs(actual_volume - expected_volume) / expected_volume < 0.01, \
            f"Volume: expected ~{expected_volume:.2f}, got {actual_volume:.2f}"
    
        # Face counts
        assert result.faces().size() == 10, \
            f"Face count: expected 10, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 10, \
            f"Planar face count: expected 10, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Edge counts
        assert result.edges().size() == 24, \
            f"Edge count: expected 24, got {result.edges().size()}"
    
        # Vertex counts
        assert result.vertices().size() == 16, \
            f"Vertex count: expected 16, got {result.vertices().size()}"
    
        # Top and bottom face Z positions
        assert abs(result.faces(">Z").val().Center().z - height) < TOL, \
            f"Top face Z: expected {height}, got {result.faces('>Z').val().Center().z}"
        assert abs(result.faces("<Z").val().Center().z - 0.0) < TOL, \
            f"Bottom face Z: expected 0.0, got {result.faces('<Z').val().Center().z}"
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0.0, got {com.x}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0.0, got {com.y}"
        assert abs(com.z - height / 2) < TOL, f"CoM Z: expected {height/2}, got {com.z}"
    
        # Solid count
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        # isInside check: center of the solid should be inside
        center_point = (0.0, 0.0, height / 2)
        assert result.val().isInside(center_point), \
            f"Center point {center_point} should be inside the solid"
    
        # isInside check: a point outside the octagon should NOT be inside
        outside_point = (radius + 1.0, 0.0, height / 2)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670441/gpt_generated.stl')
