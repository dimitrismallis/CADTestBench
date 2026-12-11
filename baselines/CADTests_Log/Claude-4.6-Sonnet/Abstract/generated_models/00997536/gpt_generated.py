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
        cyl_radius = 20.0       # cylinder radius in mm
        cyl_height = 30.0       # cylinder height in mm
        oct_diameter = 15.0     # octagon circumscribed diameter (vertex-to-vertex) in mm
        oct_radius = oct_diameter / 2.0  # 7.5 mm circumradius
    
        # --- Step 1: Create cylinder by extruding a circle ---
        result = cq.Workplane("XY").circle(cyl_radius).extrude(cyl_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_cyl = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.2f}, Expected: {expected_vol_cyl:.2f}")
        print(f"[Step 1 - Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Cylinder] BBox PASS" if (
            abs(bb.xlen - 2*cyl_radius) < 0.1 and
            abs(bb.ylen - 2*cyl_radius) < 0.1 and
            abs(bb.zlen - cyl_height) < 0.1
        ) else "[Step 1 - Cylinder] BBox MISMATCH")
        print(f"[Step 1 - Cylinder] Volume {'PASS' if abs(vol - expected_vol_cyl) < 1.0 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] Faces {'PASS' if face_count == 3 else 'MISMATCH'}")
    
        # --- Step 2: Create octagonal hole by sketching octagon on top face and cutting ---
        # polygon(nSides, diameter) — diameter is the circumscribed circle diameter (vertex-to-vertex)
        result = (
            result
            .faces(">Z")          # select top face
            .workplane()          # set workplane on top face
            .polygon(8, oct_diameter)  # regular octagon, circumscribed diameter=15mm
            .cutThruAll()         # cut through entire cylinder
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
    
        # Area of regular octagon with circumradius R = oct_radius:
        # A = 2 * sqrt(2) * R^2
        oct_area = 2 * math.sqrt(2) * oct_radius**2
        expected_vol_final = expected_vol_cyl - oct_area * cyl_height
    
        face_count2 = result.faces().size()
        cyl_faces2 = result.faces("%Cylinder").size()
        plane_faces2 = result.faces("%Plane").size()
    
        print(f"\n[Step 2 - Octagonal Hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Octagonal Hole] Expected BBox: x={2*cyl_radius:.2f}, y={2*cyl_radius:.2f}, z={cyl_height:.2f}")
        print(f"[Step 2 - Octagonal Hole] Volume: {vol2:.2f}, Expected ~{expected_vol_final:.2f}")
        print(f"[Step 2 - Octagonal Hole] Total faces: {face_count2}")
        print(f"[Step 2 - Octagonal Hole] Cylindrical faces: {cyl_faces2} (expected 1)")
        print(f"[Step 2 - Octagonal Hole] Planar faces: {plane_faces2} (expected: 2 caps + 8 octagon walls = 10)")
        print(f"[Step 2 - Octagonal Hole] BBox {'PASS' if abs(bb2.xlen - 2*cyl_radius) < 0.1 and abs(bb2.ylen - 2*cyl_radius) < 0.1 and abs(bb2.zlen - cyl_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Octagonal Hole] Volume {'PASS' if abs(vol2 - expected_vol_final) / expected_vol_final < 0.02 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_final = result.val().BoundingBox()
    
        # Bounding box should still match the cylinder outer dimensions
        assert abs(bb_final.xlen - 2*cyl_radius) < TOL, \
            f"BBox X: expected {2*cyl_radius:.2f}, got {bb_final.xlen:.2f}"
        assert abs(bb_final.ylen - 2*cyl_radius) < TOL, \
            f"BBox Y: expected {2*cyl_radius:.2f}, got {bb_final.ylen:.2f}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"BBox Z: expected {cyl_height:.2f}, got {bb_final.zlen:.2f}"
    
        # Volume: cylinder minus octagonal prism
        oct_area_check = 2 * math.sqrt(2) * oct_radius**2
        expected_vol_check = math.pi * cyl_radius**2 * cyl_height - oct_area_check * cyl_height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_check) / expected_vol_check < 0.02, \
            f"Volume: expected ~{expected_vol_check:.2f}, got {actual_vol:.2f}"
    
        # Should have exactly 1 cylindrical face (outer wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Should have 10 planar faces: 2 annular caps (top/bottom) + 8 octagon side walls
        assert result.faces("%Plane").size() == 10, \
            f"Planar faces: expected 10, got {result.faces('%Plane').size()}"
    
        # Total faces = 1 cylindrical + 10 planar = 11
        assert result.faces().size() == 11, \
            f"Total faces: expected 11, got {result.faces().size()}"
    
        # The octagonal hole should pass through: check a point at center is outside the solid
        center_point = (0, 0, cyl_height / 2)
        solid_shape = result.val()
        is_inside = solid_shape.isInside(center_point)
        assert not is_inside, \
            f"Center point {center_point} should be OUTSIDE (inside the hole), but isInside={is_inside}"
    
        # A point on the outer cylinder wall region should be inside the solid
        outer_point = (cyl_radius * 0.8, 0, cyl_height / 2)
        assert solid_shape.isInside(outer_point), \
            f"Outer point {outer_point} should be INSIDE the solid, but isInside={solid_shape.isInside(outer_point)}"
    
        print(f"\n[Final Verification] All assertions PASSED.")
        print(f"[Final Verification] Cylinder radius={cyl_radius}, height={cyl_height}")
        print(f"[Final Verification] Octagon circumradius={oct_radius}, diameter={oct_diameter}")
        print(f"[Final Verification] Final volume={actual_vol:.2f} mm³")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997536/gpt_generated.stl')
