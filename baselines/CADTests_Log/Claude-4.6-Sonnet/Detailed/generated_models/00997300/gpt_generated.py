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
        cyl_height = 0.375
        cyl_diameter = 1.5
        cyl_radius = cyl_diameter / 2  # 0.75
    
        central_hole_diameter = 0.1875
        central_hole_radius = central_hole_diameter / 2  # 0.09375
    
        small_hole_diameter = 0.1125
        small_hole_radius = small_hole_diameter / 2  # 0.05625
        small_hole_offset = 0.24375  # distance from center
    
        # --- Step 1: Create base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base Cylinder] Expected: x={cyl_diameter:.4f}, y={cyl_diameter:.4f}, z={cyl_height:.4f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base Cylinder] Faces: {result.faces().size()} (expected: 3 for cylinder: top, bottom, side)")
        print(f"[Step 1 - Base Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.001 and abs(bb.zlen - cyl_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create central hole ---
        result = result.faces(">Z").workplane().hole(central_hole_diameter)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        central_hole_vol = math.pi * central_hole_radius**2 * cyl_height
        expected_vol_after_central = expected_vol - central_hole_vol
        print(f"\n[Step 2 - Central Hole] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Central Hole] Volume: {vol:.6f}, Expected: {expected_vol_after_central:.6f}")
        print(f"[Step 2 - Central Hole] Faces: {result.faces().size()} (expected: 4: top, bottom, outer cyl, inner cyl)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Central Hole] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 2 - Central Hole] {'PASS' if abs(vol - expected_vol_after_central) < 0.001 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Add three smaller holes in triangular formation ---
        # Angles: 0°, 120°, 240°
        angles_deg = [0, 120, 240]
        small_hole_points = [
            (small_hole_offset * math.cos(math.radians(a)),
             small_hole_offset * math.sin(math.radians(a)))
            for a in angles_deg
        ]
        print(f"\n[Step 3 - Small Holes] Hole positions: {[(f'{x:.5f}', f'{y:.5f}') for x, y in small_hole_points]}")
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(small_hole_points)
            .hole(small_hole_diameter)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        small_hole_vol_each = math.pi * small_hole_radius**2 * cyl_height
        expected_vol_final = expected_vol_after_central - 3 * small_hole_vol_each
        print(f"[Step 3 - Small Holes] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 3 - Small Holes] Volume: {vol:.6f}, Expected: {expected_vol_final:.6f}")
        print(f"[Step 3 - Small Holes] Faces: {result.faces().size()} (expected: 4 + 3 small cyl = 7 total? or more)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Small Holes] Cylindrical faces: {cyl_faces} (expected: 5: 1 outer + 1 central + 3 small)")
        print(f"[Step 3 - Small Holes] {'PASS' if abs(vol - expected_vol_final) < 0.001 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - cyl_diameter) < TOL, f"X extent: expected {cyl_diameter}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_diameter) < TOL, f"Y extent: expected {cyl_diameter}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_height) < TOL, f"Z extent: expected {cyl_height}, got {bb.zlen}"
    
        # Volume check
        final_vol = result.val().Volume()
        expected_final_vol = (
            math.pi * cyl_radius**2 * cyl_height
            - math.pi * central_hole_radius**2 * cyl_height
            - 3 * math.pi * small_hole_radius**2 * cyl_height
        )
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.6f}, got {final_vol:.6f}"
    
        # Cylindrical face count: 1 outer + 1 central hole + 3 small holes = 5
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 5, f"Cylindrical faces: expected 5, got {cyl_face_count}"
    
        # Check that the central hole exists by verifying a point at center is NOT inside the solid
        center_point = (0, 0, 0)
        is_inside = result.val().isInside(center_point)
        assert not is_inside, f"Center point should be inside the hole (not solid), but isInside={is_inside}"
    
        # Check that a point on the outer edge is NOT inside the solid
        outer_point = (cyl_radius + 0.1, 0, 0)
        assert not result.val().isInside(outer_point), \
            f"Point outside cylinder should not be inside solid"
    
        # Check that a point in the solid body is inside
        mid_point = (0.5, 0, 0)  # between central hole and outer edge
        assert result.val().isInside(mid_point), \
            f"Point in solid body should be inside, but isInside=False"
    
        # Check small hole positions: points at hole centers should NOT be inside solid
        for angle_deg in angles_deg:
            hx = small_hole_offset * math.cos(math.radians(angle_deg))
            hy = small_hole_offset * math.sin(math.radians(angle_deg))
            hole_center = (hx, hy, 0)
            assert not result.val().isInside(hole_center), \
                f"Small hole center at ({hx:.4f}, {hy:.4f}, 0) should be inside hole, but isInside=True"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] Volume: {final_vol:.6f} (expected: {expected_final_vol:.6f})")
        print(f"[Final Verification] Cylindrical faces: {cyl_face_count}")
        print(f"[Final Verification] BBox: {bb.xlen:.4f} x {bb.ylen:.4f} x {bb.zlen:.4f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997300/gpt_generated.stl')
