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
        height     = 0.381001
        outer_dia  = 1.5
        outer_rad  = outer_dia / 2.0       # 0.75
        hole_dia   = 0.060198
        hole_rad   = hole_dia / 2.0        # 0.030099
    
        # --- Step 1: Create the outer cylinder ---
        # Draw a circle on XY plane and extrude positively to form the cylinder.
        # Using centered=True (default) so the cylinder is centered at origin in Z.
        result = (
            cq.Workplane("XY")
            .circle(outer_rad)
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_cyl = math.pi * outer_rad**2 * height
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        print(f"[Step 1 - Outer Cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Outer Cylinder] Expected BBox: x={outer_dia:.6f}, y={outer_dia:.6f}, z={height:.6f}")
        print(f"[Step 1 - Outer Cylinder] Volume: {vol:.6f}, Expected: {expected_vol_cyl:.6f}")
        print(f"[Step 1 - Outer Cylinder] Face count: {face_count} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Outer Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Outer Cylinder] BBox X PASS" if abs(bb.xlen - outer_dia) < 0.001 else f"[Step 1 - Outer Cylinder] BBox X MISMATCH: got {bb.xlen}")
        print(f"[Step 1 - Outer Cylinder] BBox Y PASS" if abs(bb.ylen - outer_dia) < 0.001 else f"[Step 1 - Outer Cylinder] BBox Y MISMATCH: got {bb.ylen}")
        print(f"[Step 1 - Outer Cylinder] BBox Z PASS" if abs(bb.zlen - height) < 0.001 else f"[Step 1 - Outer Cylinder] BBox Z MISMATCH: got {bb.zlen}")
        print(f"[Step 1 - Outer Cylinder] Volume PASS" if abs(vol - expected_vol_cyl) / expected_vol_cyl < 0.01 else f"[Step 1 - Outer Cylinder] Volume MISMATCH")
    
        # --- Step 2: Create the vertical through-hole at the center ---
        # Select the top face, set workplane, draw a small circle at center, cut through all.
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(hole_rad)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol_hole = math.pi * hole_rad**2 * height
        expected_vol_final = expected_vol_cyl - expected_vol_hole
        face_count2 = result.faces().size()
        cyl_faces2  = result.faces("%Cylinder").size()
        planar_faces2 = result.faces("%Plane").size()
        print(f"\n[Step 2 - Through Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Through Hole] Volume: {vol2:.6f}, Expected: {expected_vol_final:.6f}")
        print(f"[Step 2 - Through Hole] Face count: {face_count2} (expected 4: top, bottom, outer cyl, inner cyl)")
        print(f"[Step 2 - Through Hole] Cylindrical faces: {cyl_faces2} (expected 2: outer + inner)")
        print(f"[Step 2 - Through Hole] Planar faces: {planar_faces2} (expected 2: top + bottom annuli)")
        print(f"[Step 2 - Through Hole] Volume PASS" if abs(vol2 - expected_vol_final) / expected_vol_final < 0.01 else f"[Step 2 - Through Hole] Volume MISMATCH: got {vol2:.6f}, expected {expected_vol_final:.6f}")
        print(f"[Step 2 - Through Hole] Cyl faces PASS" if cyl_faces2 == 2 else f"[Step 2 - Through Hole] Cyl faces MISMATCH: got {cyl_faces2}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_f.xlen - outer_dia) < TOL, \
            f"BBox X: expected {outer_dia}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - outer_dia) < TOL, \
            f"BBox Y: expected {outer_dia}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb_f.zlen}"
    
        # Volume check: cylinder minus hole
        expected_vol = math.pi * outer_rad**2 * height - math.pi * hole_rad**2 * height
        assert abs(vol_f - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {vol_f:.6f}"
    
        # Face count: 2 planar (top/bottom annuli) + 2 cylindrical (outer + inner hole)
        total_faces = result.faces().size()
        assert total_faces == 4, \
            f"Total faces: expected 4, got {total_faces}"
    
        # Cylindrical face count: outer cylinder + inner hole wall
        cyl_f = result.faces("%Cylinder").size()
        assert cyl_f == 2, \
            f"Cylindrical faces: expected 2, got {cyl_f}"
    
        # Planar face count: top and bottom annular faces
        plane_f = result.faces("%Plane").size()
        assert plane_f == 2, \
            f"Planar faces: expected 2, got {plane_f}"
    
        # Verify hole exists: a point at the center of the cylinder should be OUTSIDE the solid
        # (because the hole removes material at center)
        solid = result.val()
        center_point = (0.0, 0.0, height / 2.0)  # center of hole at mid-height
        # The hole center should NOT be inside the solid
        assert not solid.isInside(center_point, tolerance=1e-4), \
            f"Center point {center_point} should be outside solid (inside hole), but isInside returned True"
    
        # Verify a point on the outer body IS inside the solid
        body_point = (outer_rad * 0.5, 0.0, height / 2.0)
        assert solid.isInside(body_point, tolerance=1e-4), \
            f"Body point {body_point} should be inside solid, but isInside returned False"
    
        # Verify hole runs through entire height using facesIntersectedByLine
        # A vertical line through the center should intersect 2 faces (top and bottom annuli)
        faces_hit = solid.facesIntersectedByLine((0.0, 0.0, -1.0), (0.0, 0.0, 1.0))
        print(f"\n[Final] Faces intersected by vertical line through center: {len(faces_hit)}")
        assert len(faces_hit) == 0, \
            f"Vertical line through hole center should intersect 0 solid faces (passes through hole), got {len(faces_hit)}"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520776/gpt_generated.stl')
