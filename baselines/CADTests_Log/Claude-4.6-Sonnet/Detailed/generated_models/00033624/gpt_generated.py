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
        length = 0.21429   # X dimension
        width  = 0.75      # Y dimension (long axis)
        height = 0.21429   # Z dimension
        hole_diameter = 0.05371
        hole_radius   = hole_diameter / 2.0
        padding       = 0.048699  # from edge to hole center
    
        # Hole centers along Y axis (long axis)
        hole_y1 = -width / 2.0 + padding   # near -Y end
        hole_y2 =  width / 2.0 - padding   # near +Y end
        hole_x  = 0.0  # centered in X
    
        print(f"[Params] Box: {length} x {width} x {height}")
        print(f"[Params] Hole diameter: {hole_diameter}, radius: {hole_radius}")
        print(f"[Params] Hole Y positions: {hole_y1:.6f}, {hole_y2:.6f}")
        print(f"[Params] Padding check: {padding} from each end")
    
        # --- Step 1: Create the base box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"\n[Step 1 - Base Box] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base Box] Expected:    x={length}, y={width}, z={height}")
        print(f"[Step 1 - Base Box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base Box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Box] X {'PASS' if abs(bb.xlen - length) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Y {'PASS' if abs(bb.ylen - width) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Z {'PASS' if abs(bb.zlen - height) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Volume {'PASS' if abs(vol - expected_vol) < 1e-6 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Faces {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Add two cylindrical through-holes ---
        # Place workplane on top face, push two hole center points, drill through
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_x, hole_y1), (hole_x, hole_y2)])
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        hole_vol_each = math.pi * hole_radius**2 * height
        expected_vol2 = expected_vol - 2 * hole_vol_each
        print(f"\n[Step 2 - Holes] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 2 - Holes] Total faces: {total_faces} (expected: 8 = 6 box + 2 hole cylinders)")
        print(f"[Step 2 - Holes] BBox unchanged X {'PASS' if abs(bb2.xlen - length) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] BBox unchanged Y {'PASS' if abs(bb2.ylen - width) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] BBox unchanged Z {'PASS' if abs(bb2.zlen - height) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Volume {'PASS' if abs(vol2 - expected_vol2) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Holes] Cyl faces {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
    
        # --- Debug: Verify hole positions via facesIntersectedByLine ---
        solid = result.val()
        # Check hole 1: shoot ray from below hole center upward
        pt1 = (hole_x, hole_y1, -height)
        axis_up = (0, 0, 1)
        faces_hit1 = solid.facesIntersectedByLine(pt1, axis_up)
        print(f"\n[Step 2 - Hole pos check] Hole1 at y={hole_y1:.6f}: faces hit by vertical ray = {len(faces_hit1)} (expected 0 through hole, or 2 if solid)")
        # A ray through the hole center should NOT hit the cylindrical face but should pass through
        # Actually it should hit 0 planar faces if it goes through the hole
        # Let's check: ray from outside below, going up through hole center
        pt1_outside = (hole_x, hole_y1, bb2.zmin - 0.01)
        faces_hit1b = solid.facesIntersectedByLine(pt1_outside, axis_up)
        print(f"[Step 2 - Hole pos check] Hole1 ray from below: faces intersected = {len(faces_hit1b)} (expect 0 = hole goes through)")
    
        pt2_outside = (hole_x, hole_y2, bb2.zmin - 0.01)
        faces_hit2b = solid.facesIntersectedByLine(pt2_outside, axis_up)
        print(f"[Step 2 - Hole pos check] Hole2 ray from below: faces intersected = {len(faces_hit2b)} (expect 0 = hole goes through)")
    
        # Check a point NOT in a hole (center of box) - should hit 2 faces (bottom and top)
        pt_center = (0.0, 0.0, bb2.zmin - 0.01)
        faces_center = solid.facesIntersectedByLine(pt_center, axis_up)
        print(f"[Step 2 - Hole pos check] Center ray (no hole): faces intersected = {len(faces_center)} (expect 2 = top and bottom)")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Bounding box dimensions
        assert abs(bb_final.xlen - length) < TOL, \
            f"X dimension: expected {length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - width) < TOL, \
            f"Y dimension: expected {width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z dimension: expected {height}, got {bb_final.zlen}"
    
        # Volume: box minus two cylindrical holes
        hole_vol_each = math.pi * hole_radius**2 * height
        expected_vol_final = length * width * height - 2 * hole_vol_each
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Cylindrical faces: exactly 2 (one per hole)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, \
            f"Cylindrical faces: expected 2, got {cyl_face_count}"
    
        # Total faces: 6 (box) + 2 (cylinder walls) = 8
        total_face_count = result.faces().size()
        assert total_face_count == 8, \
            f"Total faces: expected 8, got {total_face_count}"
    
        # Holes go through: ray through each hole center should intersect 0 planar faces
        solid_final = result.val()
        ray_h1 = solid_final.facesIntersectedByLine(
            (hole_x, hole_y1, bb_final.zmin - 0.01), (0, 0, 1)
        )
        assert len(ray_h1) == 0, \
            f"Hole 1 not through: ray intersected {len(ray_h1)} faces (expected 0)"
    
        ray_h2 = solid_final.facesIntersectedByLine(
            (hole_x, hole_y2, bb_final.zmin - 0.01), (0, 0, 1)
        )
        assert len(ray_h2) == 0, \
            f"Hole 2 not through: ray intersected {len(ray_h2)} faces (expected 0)"
    
        # Solid body at center (no hole there) should be hit by ray
        ray_center = solid_final.facesIntersectedByLine(
            (0.0, 0.0, bb_final.zmin - 0.01), (0, 0, 1)
        )
        assert len(ray_center) == 2, \
            f"Center ray: expected 2 face intersections (top+bottom), got {len(ray_center)}"
    
        # Hole center positions: verify isInside is False at hole centers (mid-height)
        mid_z = (bb_final.zmin + bb_final.zmax) / 2.0
        pt_hole1_center = cq.Vector(hole_x, hole_y1, mid_z)
        pt_hole2_center = cq.Vector(hole_x, hole_y2, mid_z)
        assert not solid_final.isInside(pt_hole1_center), \
            f"Hole 1 center should be outside solid (inside hole), but isInside=True"
        assert not solid_final.isInside(pt_hole2_center), \
            f"Hole 2 center should be outside solid (inside hole), but isInside=True"
    
        # Solid material exists between holes (center of box should be inside)
        pt_solid_center = cq.Vector(0.0, 0.0, mid_z)
        assert solid_final.isInside(pt_solid_center), \
            f"Box center should be inside solid, but isInside=False"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00033624/gpt_generated.stl')
