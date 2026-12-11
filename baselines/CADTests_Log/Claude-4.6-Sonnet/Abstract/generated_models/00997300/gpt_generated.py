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
        cyl_radius = 40.0
        cyl_height = 20.0
        cyl_diameter = cyl_radius * 2  # 80
    
        center_hole_diameter = cyl_diameter / 8.0  # 10.0
        center_hole_radius = center_hole_diameter / 2.0  # 5.0
    
        small_hole_diameter = 6.0   # smaller than center hole (10)
        small_hole_radius = small_hole_diameter / 2.0  # 3.0
        small_hole_offset = 20.0    # radial distance from center for the 3 holes
    
        # --- Step 1: Create the large, short base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected bbox: x={cyl_diameter:.2f}, y={cyl_diameter:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base Cylinder] Faces: {result.faces().size()} (expected: 3 for cylinder: top, bottom, side)")
        print(f"[Step 1 - Base Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.1 and abs(bb.ylen - cyl_diameter) < 0.1 and abs(bb.zlen - cyl_height) < 0.1 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Create center through-hole (diameter = cyl_diameter/8 = 10) ---
        result = result.faces(">Z").workplane().hole(center_hole_diameter)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        center_hole_vol = math.pi * center_hole_radius**2 * cyl_height
        expected_vol_after_center = math.pi * cyl_radius**2 * cyl_height - center_hole_vol
        print(f"\n[Step 2 - Center Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Center Hole] Volume: {vol:.2f}, Expected: {expected_vol_after_center:.2f}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Center Hole] Cylindrical faces: {cyl_faces} (expected: 2 — outer + center hole)")
        print(f"[Step 2 - Center Hole] Total faces: {result.faces().size()} (expected: 4 — top, bottom, outer cyl, inner cyl)")
        print(f"[Step 2 - Center Hole] {'PASS' if abs(vol - expected_vol_after_center) / expected_vol_after_center < 0.01 else 'MISMATCH: volume after center hole wrong'}")
    
        # --- Step 3: Create three small holes in triangular formation ---
        # Place 3 holes at 120° intervals at radial offset from center
        # Angles: 90°, 210°, 330° (or 0°, 120°, 240°)
        angles_deg = [90.0, 210.0, 330.0]
        hole_points = [
            (small_hole_offset * math.cos(math.radians(a)),
             small_hole_offset * math.sin(math.radians(a)))
            for a in angles_deg
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(hole_points)
            .hole(small_hole_diameter)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        small_hole_vol_each = math.pi * small_hole_radius**2 * cyl_height
        expected_vol_final = (math.pi * cyl_radius**2 * cyl_height
                              - center_hole_vol
                              - 3 * small_hole_vol_each)
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print(f"\n[Step 3 - Three Small Holes] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Three Small Holes] Volume: {vol:.2f}, Expected: {expected_vol_final:.2f}")
        print(f"[Step 3 - Three Small Holes] Cylindrical faces: {cyl_faces} (expected: 5 — outer + center + 3 small)")
        print(f"[Step 3 - Three Small Holes] Total faces: {total_faces}")
        print(f"[Step 3 - Three Small Holes] {'PASS' if abs(vol - expected_vol_final) / expected_vol_final < 0.01 else 'MISMATCH: volume after small holes wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
        VOL_TOL = 0.01  # 1% tolerance
    
        bb = result.val().BoundingBox()
        # Bounding box should still match the outer cylinder
        assert abs(bb.xlen - cyl_diameter) < TOL, \
            f"BBox X: expected {cyl_diameter}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - cyl_diameter) < TOL, \
            f"BBox Y: expected {cyl_diameter}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - cyl_height) < TOL, \
            f"BBox Z: expected {cyl_height}, got {bb.zlen:.4f}"
    
        # Volume check
        final_vol = result.val().Volume()
        expected_vol_final = (math.pi * cyl_radius**2 * cyl_height
                              - math.pi * center_hole_radius**2 * cyl_height
                              - 3 * math.pi * small_hole_radius**2 * cyl_height)
        assert abs(final_vol - expected_vol_final) / expected_vol_final < VOL_TOL, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {final_vol:.2f}"
    
        # Cylindrical face count: outer (1) + center hole (1) + 3 small holes (3) = 5
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 5, \
            f"Cylindrical faces: expected 5, got {cyl_face_count}"
    
        # Total face count: 2 flat (top/bottom annular) + 5 cylindrical = 7
        # (top and bottom are each one planar face with holes = still 1 face each in OCCT)
        total_face_count = result.faces().size()
        print(f"[Final] Total faces: {total_face_count}")
        # At minimum we expect 7 faces (2 planar + 5 cylindrical)
        assert total_face_count >= 7, \
            f"Total faces: expected >= 7, got {total_face_count}"
    
        # Check center hole is at origin: the center hole cylindrical face should be centered at (0,0,0)
        # Verify the solid contains a point just inside the outer cylinder wall
        solid = result.val()
        assert solid.isInside((cyl_radius * 0.9, 0, 0)), \
            "Point near outer edge should be inside solid"
    
        # Verify center hole is actually a hole (point at center should be outside solid)
        assert not solid.isInside((0, 0, 0)), \
            "Center point should be outside solid (center hole goes through)"
    
        # Verify one of the small holes is actually a hole
        hole_center_x = small_hole_offset * math.cos(math.radians(90.0))
        hole_center_y = small_hole_offset * math.sin(math.radians(90.0))
        assert not solid.isInside((hole_center_x, hole_center_y, 0)), \
            f"Small hole center at ({hole_center_x:.1f}, {hole_center_y:.1f}, 0) should be outside solid"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997300/gpt_generated.stl')
