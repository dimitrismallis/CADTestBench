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
        cyl_diameter = 1.27949
        cyl_radius = cyl_diameter / 2.0  # 0.639745
        cyl_height = 0.1  # thin disc; no height specified in prompt
        rect_length = 0.787604
        rect_width = 0.506095
    
        # --- Step 1: Create the cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={cyl_diameter:.5f}, y={cyl_diameter:.5f}, z={cyl_height:.5f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Cylinder] Face count: {face_count} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(bb.xlen - cyl_diameter) < 0.001 and abs(bb.ylen - cyl_diameter) < 0.001 and abs(bb.zlen - cyl_height) < 0.001 else 'MISMATCH: cylinder dimensions wrong'}")
    
        # --- Step 2: Cut rectangular hole through the center ---
        result = (
            result
            .faces(">Z").workplane()
            .rect(rect_length, rect_width)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        rect_vol = rect_length * rect_width * cyl_height
        expected_vol2 = expected_vol - rect_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Rect Cut] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Rect Cut] Volume: {vol2:.6f}, Expected ~{expected_vol2:.6f}")
        print(f"[Step 2 - Rect Cut] Total faces: {face_count2}")
        print(f"[Step 2 - Rect Cut] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 2 - Rect Cut] Planar faces: {plane_faces} (expected: 2 top/bottom + 4 rect walls = 6)")
        # Check bounding box unchanged (cut doesn't change outer bounds)
        print(f"[Step 2 - Rect Cut] BBox X: {'PASS' if abs(bb2.xlen - cyl_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Rect Cut] BBox Y: {'PASS' if abs(bb2.ylen - cyl_diameter) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Rect Cut] BBox Z: {'PASS' if abs(bb2.zlen - cyl_height) < 0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box should still match cylinder outer dimensions
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"BBox X: expected {cyl_diameter:.5f}, got {bb_final.xlen:.5f}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"BBox Y: expected {cyl_diameter:.5f}, got {bb_final.ylen:.5f}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"BBox Z: expected {cyl_height:.5f}, got {bb_final.zlen:.5f}"
    
        # Volume: cylinder minus rectangle cutout
        vol_final = result.val().Volume()
        expected_vol_final = math.pi * cyl_radius**2 * cyl_height - rect_length * rect_width * cyl_height
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Should have exactly 1 cylindrical face (outer curved surface)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Should have planar faces: 2 annular top/bottom + 4 rectangle walls = 6
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Rectangle fits inside cylinder: rect half-diagonal < cylinder radius
        rect_half_diag = math.sqrt((rect_length/2)**2 + (rect_width/2)**2)
        assert rect_half_diag < cyl_radius, \
            f"Rectangle half-diagonal {rect_half_diag:.5f} exceeds cylinder radius {cyl_radius:.5f}"
    
        # Center of mass should be at origin (symmetric cut)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.5f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.5f}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected 0, got {com.z:.5f}"
    
        # Verify the rectangular hole exists: a point at center should be outside the solid
        center_point = (0.0, 0.0, 0.0)
        assert not result.val().isInside(center_point), \
            f"Center point should be outside (inside the rectangular hole), but isInside returned True"
    
        # A point on the cylinder body (outside rect, inside cylinder) should be inside
        body_point = (cyl_radius * 0.8, 0.0, 0.0)  # along X, outside rect width/2
        assert result.val().isInside(body_point), \
            f"Body point {body_point} should be inside the solid, but isInside returned False"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00039227/gpt_generated.stl')
