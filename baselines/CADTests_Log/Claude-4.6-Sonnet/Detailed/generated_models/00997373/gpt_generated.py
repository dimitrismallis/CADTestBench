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
        length = 1.5          # X dimension
        width  = 0.016304     # Y dimension
        height = 1.22283      # Z dimension
    
        hole_diameter = 0.130435
        hole_radius   = hole_diameter / 2.0  # 0.0652175
    
        # Box is centered at origin:
        # X: from -0.75 to +0.75
        # Y: from -0.008152 to +0.008152
        # Z: from -0.611415 to +0.611415
    
        # Hole X position: 0.433378 from left edge (-0.75)
        hole_x = -0.75 + 0.433378  # = -0.316622
    
        # Holes arranged along Z (height), spaced 0.195652 apart
        # Center the group of 3 holes vertically
        spacing = 0.195652
        hole_z0 = -spacing        # -0.195652
        hole_z1 =  0.0
        hole_z2 = +spacing        # +0.195652
    
        hole_positions_z = [hole_z0, hole_z1, hole_z2]
    
        # Note: hole_diameter (0.130435) >> box width/Y (0.016304)
        # The cylinder is much fatter than the box is thick in Y.
        # The cylindrical surface intersects the large XZ faces,
        # producing 2 cylindrical face arcs per hole (front + back arc).
        # Total cylindrical faces = 3 holes × 2 arcs = 6.
    
        # --- Step 1: Create base rectangular box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected:    x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 1 - Base box] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut three cylindrical holes through the width (Y axis) ---
        # Holes go through Y direction (the thin dimension = width = 0.016304)
        # Build each hole as a cylinder oriented along Y, then subtract it.
        cyl_height = width * 2.0  # slightly more than width to ensure full cut
    
        for hz in hole_positions_z:
            # Create a cylinder centered at (hole_x, 0, hz), axis along Y
            # Start from XY plane, transform to position, rotate 90° about X to align with Y
            cyl = (
                cq.Workplane("XY")
                .transformed(offset=cq.Vector(hole_x, 0, hz), rotate=cq.Vector(90, 0, 0))
                .circle(hole_radius)
                .extrude(cyl_height, both=True)
            )
            result = result.cut(cyl)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        solid_vol = length * width * height
        hole_vol_each = math.pi * hole_radius**2 * width
        expected_vol_with_holes = solid_vol - 3 * hole_vol_each
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print(f"[Step 2 - Holes] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Holes] Volume: {vol:.8f}")
        print(f"[Step 2 - Holes] Expected volume (approx): {expected_vol_with_holes:.8f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 6)")
        print(f"[Step 2 - Holes] Total faces: {total_faces}")
        vol_diff_pct = abs(vol - expected_vol_with_holes) / expected_vol_with_holes * 100
        print(f"[Step 2 - Holes] Volume diff: {vol_diff_pct:.4f}%")
        print(f"[Step 2 - Holes] {'PASS' if cyl_faces == 6 else f'MISMATCH: expected 6 cylindrical faces, got {cyl_faces}'}")
    
        # --- Debug: Verify hole positions ---
        shape = result.val()
        for i, hz in enumerate(hole_positions_z):
            pt_in_hole = (hole_x, 0.0, hz)
            inside = shape.isInside(pt_in_hole)
            print(f"[Step 2 - Holes] Hole {i+1} center {pt_in_hole} isInside: {inside} (expected: False = it's a hole)")
    
        # Check that a point away from holes IS inside the solid
        pt_solid = (0.3, 0.0, 0.0)
        print(f"[Step 2 - Holes] Solid point {pt_solid} isInside: {shape.isInside(pt_solid)} (expected: True)")
    
        # --- Debug: Ray test along Y through solid region (not through a hole) ---
        # Shoot ray along Y through a point that is in the solid (not in a hole)
        # Use X=0.3 (far from holes at X=-0.316622), Z=0.0
        pt_ray = (0.3, -width * 2, 0.0)
        faces_hit_solid = shape.facesIntersectedByLine(pt_ray, (0, 1, 0))
        print(f"[Step 2 - Ray solid] Ray along Y through solid (x=0.3): hits {len(faces_hit_solid)} faces (expected: 2)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen}"
    
        # Volume check (holes reduce volume)
        solid_vol = length * width * height
        hole_vol_each = math.pi * hole_radius**2 * width
        expected_vol = solid_vol - 3 * hole_vol_each
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.05, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical faces: hole_diameter (0.130435) >> box_width (0.016304)
        # Each hole's cylindrical surface is clipped by the two large flat faces (±Y),
        # producing 2 cylindrical arc faces per hole → 3 holes × 2 = 6 total
        actual_cyl_faces = result.faces("%Cylinder").size()
        assert actual_cyl_faces == 6, \
            f"Cylindrical faces: expected 6, got {actual_cyl_faces}"
    
        # Hole centers should NOT be inside the solid
        shape = result.val()
        for i, hz in enumerate(hole_positions_z):
            pt = (hole_x, 0.0, hz)
            assert not shape.isInside(pt), \
                f"Hole {i+1} center {pt} should be inside a hole (not solid), but isInside=True"
    
        # A point clearly in the solid body (away from holes) should be inside
        pt_solid = (0.3, 0.0, 0.0)
        assert shape.isInside(pt_solid), \
            f"Point {pt_solid} should be inside the solid, but isInside=False"
    
        # Ray along Y through solid region (not a hole) should hit exactly 2 flat faces
        pt_ray = (0.3, -width * 2, 0.0)
        faces_hit = shape.facesIntersectedByLine(pt_ray, (0, 1, 0))
        assert len(faces_hit) == 2, \
            f"Ray along Y through solid: expected 2 faces hit, got {len(faces_hit)}"
    
        # Ray along Y through hole center should hit 0 faces (open hole, no material)
        for i, hz in enumerate(hole_positions_z):
            pt_hole_ray = (hole_x, -width * 2, hz)
            faces_hit_hole = shape.facesIntersectedByLine(pt_hole_ray, (0, 1, 0))
            print(f"[Final verify] Hole {i+1} ray along Y: hits {len(faces_hit_hole)} faces (expected: 0 = open hole)")
            assert len(faces_hit_hole) == 0, \
                f"Hole {i+1}: ray along Y through hole center should hit 0 faces, got {len(faces_hit_hole)}"
    
        # Verify hole spacing: check that points between holes are solid
        # Between hole 1 and hole 2 in Z, at hole_x, should be solid
        pt_between = (hole_x, 0.0, (hole_z0 + hole_z1) / 2.0)
        # This point is between holes in Z but at hole_x — it should be solid
        # (holes are cylinders along Y, so between them in Z is solid)
        assert shape.isInside(pt_between), \
            f"Point between holes {pt_between} should be inside solid, but isInside=False"
    
        # Verify hole X position: point at correct X but wrong Z should be solid
        pt_wrong_z = (hole_x, 0.0, hole_z2 + spacing * 2)
        if abs(pt_wrong_z[2]) < height / 2.0:  # only check if within box bounds
            assert shape.isInside(pt_wrong_z), \
                f"Point at hole X but far from holes in Z {pt_wrong_z} should be solid"
    
        print("[Final verification] ALL ASSERTIONS PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997373/gpt_generated.stl')
