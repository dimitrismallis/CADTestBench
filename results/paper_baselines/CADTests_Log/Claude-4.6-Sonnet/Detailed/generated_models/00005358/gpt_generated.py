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
        height = 0.01463
        outer_diameter = 1.5
        inner_diameter = 1.45232
        outer_radius = outer_diameter / 2.0   # 0.75
        inner_radius = inner_diameter / 2.0   # 0.72616
        wall_thickness = outer_radius - inner_radius  # 0.02384
    
        print(f"[Params] height={height}, outer_r={outer_radius}, inner_r={inner_radius}, wall={wall_thickness:.5f}")
    
        # --- Step 1: Create outer cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * outer_radius**2 * height
        face_count = result.faces().size()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={outer_diameter:.5f}, y={outer_diameter:.5f}, z={height:.5f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Outer Cylinder] Faces: {face_count} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Outer Cylinder] BBox X: {'PASS' if abs(bb.xlen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] BBox Y: {'PASS' if abs(bb.ylen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] BBox Z: {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer Cylinder] Volume: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Cut inner hole to create ring ---
        result = result.faces(">Z").workplane().hole(inner_diameter)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_ring = math.pi * (outer_radius**2 - inner_radius**2) * height
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Ring (hole cut)] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - Ring (hole cut)] Expected BBox: x={outer_diameter:.5f}, y={outer_diameter:.5f}, z={height:.5f}")
        print(f"[Step 2 - Ring (hole cut)] Volume: {vol:.6f}, Expected: {expected_vol_ring:.6f}")
        print(f"[Step 2 - Ring (hole cut)] Total Faces: {face_count} (expected: 4 for a ring)")
        print(f"[Step 2 - Ring (hole cut)] Cylindrical Faces: {cyl_faces} (expected: 2 - inner and outer)")
        print(f"[Step 2 - Ring (hole cut)] BBox X: {'PASS' if abs(bb.xlen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Ring (hole cut)] BBox Y: {'PASS' if abs(bb.ylen - outer_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Ring (hole cut)] BBox Z: {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Ring (hole cut)] Volume: {'PASS' if abs(vol - expected_vol_ring) / expected_vol_ring < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Ring (hole cut)] Cyl Faces: {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_diameter) < TOL, \
            f"BBox X: expected {outer_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - outer_diameter) < TOL, \
            f"BBox Y: expected {outer_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb.zlen}"
    
        # Volume check
        expected_vol_ring = math.pi * (outer_radius**2 - inner_radius**2) * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_ring) / expected_vol_ring < 0.01, \
            f"Volume: expected ~{expected_vol_ring:.6f}, got {actual_vol:.6f}"
    
        # Face count: ring should have 4 faces (top, bottom, outer cyl, inner cyl)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (inner and outer)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 2 (top and bottom)
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Center of mass should be at origin (symmetric ring)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y}"
        assert abs(center.z) < TOL * 10, f"Center Z: expected ~0, got {center.z}"
    
        # Verify hole exists: point at center should be outside the solid
        center_point = (0, 0, 0)
        assert not result.val().isInside(center_point), \
            "Center point should be outside the ring (inside the hole)"
    
        # Verify ring material exists: point at mid-wall should be inside
        mid_wall_r = (outer_radius + inner_radius) / 2.0
        mid_wall_point = (mid_wall_r, 0, 0)
        assert result.val().isInside(mid_wall_point), \
            f"Mid-wall point {mid_wall_point} should be inside the ring"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00005358/gpt_generated.stl')
