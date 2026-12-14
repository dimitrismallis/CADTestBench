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
        height = 0.010714
        outer_diameter = 1.5
        outer_radius = outer_diameter / 2  # 0.75
        inner_diameter = outer_diameter - 0.342858  # 1.157142
        inner_radius = inner_diameter / 2  # 0.578571
        wall_thickness = (outer_diameter - inner_diameter) / 2  # 0.171429
    
        hole_diameter = 0.105429
        hole_radius = hole_diameter / 2  # 0.0527145
    
        # Hole center radius = outer_radius - wall_thickness/2
        hole_center_radius = outer_diameter / 2 - (outer_diameter - inner_diameter) / 4
        # = 0.75 - 0.342858/4 = 0.75 - 0.0857145 = 0.6642855
    
        print(f"[Params] height={height}, outer_r={outer_radius}, inner_r={inner_radius}")
        print(f"[Params] wall_thickness={wall_thickness}, hole_center_radius={hole_center_radius}")
        print(f"[Params] hole_diameter={hole_diameter}")
    
        # --- Step 1: Create the outer cylinder ---
        result = cq.Workplane("XY").cylinder(height, outer_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * outer_radius**2 * height
        print(f"[Step 1 - Outer Cylinder] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Outer Cylinder] Faces: {result.faces().size()}")
        print(f"[Step 1 - Outer Cylinder] {'PASS' if abs(bb.zlen - height) < 0.001 and abs(bb.xlen - outer_diameter) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Subtract inner cylinder to create ring ---
        inner_cyl = cq.Workplane("XY").cylinder(height * 2, inner_radius)
        result = result.cut(inner_cyl)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        print(f"[Step 2 - Ring] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Ring] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 2 - Ring] Faces: {result.faces().size()}")
        print(f"[Step 2 - Ring] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Add three holes in triangular formation ---
        # Holes at 120° apart, centered at hole_center_radius from ring center
        # Place holes through the ring (along Z axis)
        angles = [0, 120, 240]  # degrees, triangular formation
    
        for angle_deg in angles:
            angle_rad = math.radians(angle_deg)
            hx = hole_center_radius * math.cos(angle_rad)
            hy = hole_center_radius * math.sin(angle_rad)
            print(f"[Step 3] Hole at angle={angle_deg}°, center=({hx:.6f}, {hy:.6f})")
    
            hole_cyl = cq.Workplane("XY").center(hx, hy).cylinder(height * 2, hole_radius)
            result = result.cut(hole_cyl)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        ring_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        holes_vol = 3 * math.pi * hole_radius**2 * height
        expected_vol = ring_vol - holes_vol
        print(f"[Step 3 - Ring+Holes] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Ring+Holes] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 3 - Ring+Holes] Faces: {result.faces().size()}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Ring+Holes] Cylindrical faces: {cyl_faces} (expected: 5 = 1 outer + 1 inner + 3 holes)")
        print(f"[Step 3 - Ring+Holes] {'PASS' if abs(vol - expected_vol) / expected_vol < 0.02 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Rotate -90 degrees around Z-axis ---
        result = result.rotate((0, 0, 0), (0, 0, 1), -90)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 4 - Rotated] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 4 - Rotated] Volume: {vol:.8f}")
        print(f"[Step 4 - Rotated] Faces: {result.faces().size()}")
        print(f"[Step 4 - Rotated] {'PASS' if abs(bb.xlen - outer_diameter) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions after rotation wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box: ring is circular, so xlen and ylen should equal outer_diameter
        assert abs(bb.xlen - outer_diameter) < TOL, f"X extent: expected {outer_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - outer_diameter) < TOL, f"Y extent: expected {outer_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Volume check: ring minus 3 holes
        ring_vol = math.pi * (outer_radius**2 - inner_radius**2) * height
        holes_vol = 3 * math.pi * hole_radius**2 * height
        expected_vol = ring_vol - holes_vol
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.8f}, got {vol:.8f}"
    
        # Cylindrical faces: outer wall + inner wall + 3 holes = 5
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, f"Cylindrical faces: expected 5, got {cyl_faces}"
    
        # Planar faces: top + bottom + 3 hole tops + 3 hole bottoms = 8
        # Actually for a ring with through-holes: top annular face + bottom annular face = 2 planar
        # The holes go through so they don't add extra planar faces
        planar_faces = result.faces("%Plane").size()
        print(f"[Final] Planar faces: {planar_faces}")
        assert planar_faces == 2, f"Planar faces: expected 2 (top+bottom annular), got {planar_faces}"
    
        # Center of mass should be near origin (ring is symmetric)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"CoM Y: expected ~0, got {com.y}"
        assert abs(com.z) < TOL, f"CoM Z: expected ~0, got {com.z}"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00521000/gpt_generated.stl')
