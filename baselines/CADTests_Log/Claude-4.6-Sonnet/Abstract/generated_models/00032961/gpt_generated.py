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
        total_length = 120.0   # total length including semi-circular ends
        width = 20.0           # width of the rectangle / diameter of semi-circles
        radius = width / 2.0   # = 10.0
        thickness = 4.0        # extrusion thickness
        hole_diameter = 8.0    # hole diameter
    
        # slot2D(length, diameter): 'length' is the TOTAL bounding box length
        # Arc centers are at ±(total_length/2 - radius) from origin
        hole_offset = total_length / 2.0 - radius  # = 50.0
    
        # Straight section length (between arc centers)
        straight_len = total_length - 2 * radius  # = 100.0
    
        # --- Step 1: Create the stadium profile using slot2D ---
        # slot2D(length, diameter) — length is total bounding box length
        profile = cq.Workplane("XY").slot2D(total_length, width, angle=0)
    
        # --- Debug: Step 1 ---
        bb = profile.val().BoundingBox()
        print(f"[Step 1 - Profile] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}")
        print(f"[Step 1 - Profile] Expected: xlen={total_length:.2f}, ylen={width:.2f}")
        print(f"[Step 1 - Profile] Arc centers at ±{hole_offset:.2f} from origin")
        print(f"[Step 1 - Profile] {'PASS' if abs(bb.xlen - total_length) < 0.1 and abs(bb.ylen - width) < 0.1 else 'MISMATCH: profile dimensions wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol = result.val().Volume()
        # Volume = (straight rectangle + full circle) * thickness
        rect_area = straight_len * width
        circle_area = math.pi * radius ** 2
        expected_vol = (rect_area + circle_area) * thickness
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={total_length:.2f}, y={width:.2f}, z={thickness:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Face count: {result.faces().size()}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb2.xlen - total_length) < 0.1 and abs(bb2.ylen - width) < 0.1 and abs(bb2.zlen - thickness) < 0.1 else 'MISMATCH: extrude dimensions wrong'}")
    
        # --- Step 3: Add two holes near each semi-circular end ---
        # Hole centers at (±hole_offset, 0) on the top face
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(-hole_offset, 0), (hole_offset, 0)])
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        hole_vol = 2 * math.pi * (hole_diameter / 2) ** 2 * thickness
        expected_vol3 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Holes] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Holes] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        print(f"[Step 3 - Holes] Cylindrical faces: {cyl_faces} (expected: 4 total: 2 holes + 2 semi-circle ends)")
        print(f"[Step 3 - Holes] Volume diff: {abs(vol3 - expected_vol3):.4f}")
        print(f"[Step 3 - Holes] BBox still correct: {'PASS' if abs(bb3.xlen - total_length) < 0.1 else 'MISMATCH: x=' + str(bb3.xlen)}")
        print(f"[Step 3 - Holes] Volume check: {'PASS' if abs(vol3 - expected_vol3) < 1.0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks — holes are inside the semi-circles so bbox unchanged
        assert abs(bb_f.xlen - total_length) < TOL, \
            f"X length: expected {total_length}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - thickness) < TOL, \
            f"Z thickness: expected {thickness}, got {bb_f.zlen:.4f}"
    
        # Volume check (within 1% tolerance)
        vol_f = result.val().Volume()
        rect_area = straight_len * width
        circle_area = math.pi * radius ** 2
        solid_vol = (rect_area + circle_area) * thickness
        hole_vol = 2 * math.pi * (hole_diameter / 2) ** 2 * thickness
        expected_vol_f = solid_vol - hole_vol
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.01, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Cylindrical faces: 2 from holes + 2 from semi-circular ends = 4 total
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 4, \
            f"Cylindrical faces: expected 4 (2 holes + 2 semi-circle ends), got {cyl_count}"
    
        # Planar faces: top, bottom, and the two flat long sides = 4 planar faces
        plane_count = result.faces("%Plane").size()
        assert plane_count == 4, \
            f"Planar faces: expected 4 (top, bottom, 2 long sides), got {plane_count}"
    
        # Holes: check that points at hole centers inside the solid are NOT inside (they're holes)
        solid_shape = result.val()
        hole1_center = cq.Vector(-hole_offset, 0, thickness / 2)
        hole2_center = cq.Vector(hole_offset, 0, thickness / 2)
        assert not solid_shape.isInside(hole1_center), \
            f"Hole 1 center should be empty (hole), but isInside returned True"
        assert not solid_shape.isInside(hole2_center), \
            f"Hole 2 center should be empty (hole), but isInside returned True"
    
        # Points well within the solid body (center of plate)
        mid_point = cq.Vector(0, 0, thickness / 2)
        assert solid_shape.isInside(mid_point), \
            f"Center of solid should be inside, but isInside returned False"
    
        # Check that the semi-circle ends are present (points near the curved ends)
        end_point_left = cq.Vector(-(total_length / 2 - 1), 0, thickness / 2)
        end_point_right = cq.Vector(total_length / 2 - 1, 0, thickness / 2)
        assert solid_shape.isInside(end_point_left), \
            f"Left semi-circle end should be inside solid"
        assert solid_shape.isInside(end_point_right), \
            f"Right semi-circle end should be inside solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        print(f"  BBox: {bb_f.xlen:.2f} x {bb_f.ylen:.2f} x {bb_f.zlen:.2f}")
        print(f"  Volume: {vol_f:.2f} (expected {expected_vol_f:.2f})")
        print(f"  Cylindrical faces: {cyl_count}")
        print(f"  Planar faces: {plane_count}")
        print(f"  Hole 1 at ({-hole_offset}, 0): correctly empty")
        print(f"  Hole 2 at ({hole_offset}, 0): correctly empty")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00032961/gpt_generated.stl')
