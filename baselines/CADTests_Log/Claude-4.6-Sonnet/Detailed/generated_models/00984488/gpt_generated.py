import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        side = 0.86802
        half = side / 2.0       # 0.43401
        radius = half            # semi-circle radius = half of diameter = half of side
        height = 0.152284
    
        # The square is centered at origin: x in [-half, +half], y in [-half, +half]
        # Semi-circle sits on top edge (y = +half), center at (0, +half), radius = half
        # Arc goes from (half, half) through (0, half+radius) to (-half, half)
        # i.e., from (0.43401, 0.43401) through (0, 0.86802) to (-0.43401, 0.43401)
    
        # --- Step 1: Draw the combined 2D profile as a closed wire ---
        # Using lineTo and threePointArc to build the profile
        profile = (
            cq.Workplane("XY")
            .moveTo(-half, -half)           # bottom-left corner
            .lineTo(half, -half)            # bottom edge →
            .lineTo(half, half)             # right edge ↑
            .threePointArc((0, half + radius), (-half, half))  # semi-circle arc
            .lineTo(-half, -half)           # left edge ↓ back to start
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        print(f"[Step 1 - Profile wire] Type: {type(wire)}")
        print(f"[Step 1 - Profile wire] Wire created successfully")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
    
        expected_xlen = side
        expected_ylen = half + radius + half  # = half + half + half = 1.5 * side = 1.30203
        expected_zlen = height
    
        # Volume = (square area + semi-circle area) * height
        square_area = side * side
        semicircle_area = 0.5 * math.pi * radius**2
        expected_vol = (square_area + semicircle_area) * height
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected:    x={expected_xlen:.6f}, y={expected_ylen:.6f}, z={expected_zlen:.6f}")
        print(f"[Step 2 - Extrude] X {'PASS' if abs(bb.xlen - expected_xlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Y {'PASS' if abs(bb.ylen - expected_ylen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Z {'PASS' if abs(bb.zlen - expected_zlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        print(f"[Step 2 - Extrude] Edge count: {edge_count}")
    
        # Face breakdown: bottom (1) + top (1) + 3 rectangular sides (3) + 1 curved side (1) = 6 total
        # Actually: bottom flat, top flat (same shape), left side, right side, bottom side, curved side = 6
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 5)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - side) < TOL, \
            f"X dimension: expected {side:.6f}, got {bb.xlen:.6f}"
    
        expected_ylen = half + radius + half
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y dimension: expected {expected_ylen:.6f}, got {bb.ylen:.6f}"
    
        assert abs(bb.zlen - height) < TOL, \
            f"Z dimension: expected {height:.6f}, got {bb.zlen:.6f}"
    
        # Volume check
        square_area = side * side
        semicircle_area = 0.5 * math.pi * radius**2
        expected_vol = (square_area + semicircle_area) * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face type checks
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 1, \
            f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        plane_faces = result.faces('%Plane').size()
        assert plane_faces == 5, \
            f"Planar faces: expected 5, got {plane_faces}"
    
        # Check bounding box min/max
        assert abs(bb.xmin - (-half)) < TOL, \
            f"xmin: expected {-half:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.xmax - half) < TOL, \
            f"xmax: expected {half:.6f}, got {bb.xmax:.6f}"
        assert abs(bb.ymin - (-half)) < TOL, \
            f"ymin: expected {-half:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - (half + radius)) < TOL, \
            f"ymax: expected {half + radius:.6f}, got {bb.ymax:.6f}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - height) < TOL, \
            f"zmax: expected {height:.6f}, got {bb.zmax:.6f}"
    
        # Check that a point inside the square region is inside the solid
        solid = result.val()
        assert solid.isInside((0, 0, height / 2)), \
            "Center of square region should be inside solid"
    
        # Check that a point inside the semi-circle region is inside the solid
        assert solid.isInside((0, half + radius * 0.5, height / 2)), \
            "Center of semi-circle region should be inside solid"
    
        # Check that a point outside the semi-circle (corner above square) is outside
        assert not solid.isInside((half * 0.9, half + radius * 0.5, height / 2)), \
            "Corner above square top-right should be outside solid"
    
        print("\n[Final verification] All assertions PASSED.")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00984488/gpt_generated.stl')
