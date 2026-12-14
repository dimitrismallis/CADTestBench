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
        outer_size = 30.0      # outer square side length (mm)
        inner_size = 24.0      # inner square side length (mm), wall = 3mm each side
        pipe_length = 60.0     # extrusion length along Y-axis (mm)
        wall_t = (outer_size - inner_size) / 2.0  # 3.0 mm
    
        # --- Step 1: Outer square in X-Z plane, extruded along Y-axis ---
        outer = (
            cq.Workplane("XZ")
            .rect(outer_size, outer_size)
            .extrude(pipe_length)
        )
    
        # --- Debug: Step 1 ---
        bb = outer.val().BoundingBox()
        vol = outer.val().Volume()
        expected_vol = outer_size * outer_size * pipe_length
        face_count = outer.faces().size()
        print(f"[Step 1 - Outer extrusion] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer extrusion] Expected BBox: x={outer_size:.2f}, y={pipe_length:.2f}, z={outer_size:.2f}")
        print(f"[Step 1 - Outer extrusion] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Outer extrusion] Face count: {face_count} (expected 6 for a box)")
        print(f"[Step 1 - Outer extrusion] BBox {'PASS' if abs(bb.xlen - outer_size) < 0.01 and abs(bb.ylen - pipe_length) < 0.01 and abs(bb.zlen - outer_size) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Outer extrusion] Volume {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Step 2: Inner square cut to create hollow bore ---
        result = (
            outer
            .faces(">Y")
            .workplane()
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (outer_size * outer_size - inner_size * inner_size) * pipe_length
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Cut inner hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cut inner hole] Expected BBox: x={outer_size:.2f}, y={pipe_length:.2f}, z={outer_size:.2f}")
        print(f"[Step 2 - Cut inner hole] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Cut inner hole] Wall thickness: {wall_t:.2f} mm on each side")
        print(f"[Step 2 - Cut inner hole] Total faces: {face_count2}")
        print(f"[Step 2 - Cut inner hole] Planar faces: {plane_faces}")
        print(f"[Step 2 - Cut inner hole] Cylindrical faces: {cyl_faces} (expected 0 for square hole)")
        print(f"[Step 2 - Cut inner hole] BBox {'PASS' if abs(bb2.xlen - outer_size) < 0.01 and abs(bb2.ylen - pipe_length) < 0.01 and abs(bb2.zlen - outer_size) < 0.01 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 2 - Cut inner hole] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.5 else 'MISMATCH: volume wrong'}")
    
        # --- Check hollow center: bore center should be outside the solid ---
        center_point = (0.0, pipe_length / 2.0, 0.0)
        is_inside_center = result.val().isInside(center_point)
        print(f"[Step 2 - Cut inner hole] Center bore point {center_point} isInside: {is_inside_center} (expected False)")
        print(f"[Step 2 - Cut inner hole] Hollow check {'PASS' if not is_inside_center else 'MISMATCH: bore center should be hollow'}")
    
        # --- Check wall existence via facesIntersectedByLine along Y ---
        # Line at X=14 (inside wall: 12 < 14 < 15), Z=5, going along +Y
        # should intersect exactly 2 faces (the two annular end faces)
        wall_line_faces = result.val().facesIntersectedByLine(
            (14.0, -10.0, 5.0), (0.0, 1.0, 0.0)
        )
        print(f"[Step 2 - Cut inner hole] Faces intersected by wall Y-line at x=14,z=5: {len(wall_line_faces)} (expected 2)")
        print(f"[Step 2 - Cut inner hole] Wall line faces {'PASS' if len(wall_line_faces) == 2 else 'MISMATCH: expected 2 end faces'}")
    
        # --- Check bore is open: line through bore center along Y hits 0 faces ---
        bore_line_faces = result.val().facesIntersectedByLine(
            (0.0, -10.0, 0.0), (0.0, 1.0, 0.0)
        )
        print(f"[Step 2 - Cut inner hole] Faces intersected by bore Y-line at x=0,z=0: {len(bore_line_faces)} (expected 0)")
        print(f"[Step 2 - Cut inner hole] Bore line faces {'PASS' if len(bore_line_faces) == 0 else 'MISMATCH: bore should be open'}")
    
        # --- Check center of mass is at pipe geometric center ---
        com = cq.Shape.centerOfMass(result.val())
        expected_cx = 0.0
        expected_cy = pipe_length / 2.0
        expected_cz = 0.0
        print(f"[Step 2 - Cut inner hole] Center of mass: ({com.x:.2f}, {com.y:.2f}, {com.z:.2f})")
        print(f"[Step 2 - Cut inner hole] Expected CoM: ({expected_cx:.2f}, {expected_cy:.2f}, {expected_cz:.2f})")
        com_ok = abs(com.x - expected_cx) < 0.1 and abs(com.y - expected_cy) < 0.1 and abs(com.z - expected_cz) < 0.1
        print(f"[Step 2 - Cut inner hole] CoM {'PASS' if com_ok else 'MISMATCH: center of mass wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_REL = 0.01  # 1% relative tolerance
    
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
        expected_vol_f = (outer_size**2 - inner_size**2) * pipe_length
    
        # Bounding box checks
        assert abs(bb_f.xlen - outer_size) < TOL, \
            f"X dimension: expected {outer_size}, got {bb_f.xlen:.4f}"
        assert abs(bb_f.ylen - pipe_length) < TOL, \
            f"Y dimension (pipe length): expected {pipe_length}, got {bb_f.ylen:.4f}"
        assert abs(bb_f.zlen - outer_size) < TOL, \
            f"Z dimension: expected {outer_size}, got {bb_f.zlen:.4f}"
    
        # Volume check: hollow pipe = (outer_area - inner_area) * length
        assert abs(vol_f - expected_vol_f) / expected_vol_f < VOL_TOL_REL, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Face count: 4 outer sides + 2 annular ends + 4 inner bore walls = 10
        assert face_count2 == 10, \
            f"Face count: expected 10 for rectangular pipe, got {face_count2}"
    
        # No cylindrical faces (square cross-section bore)
        assert cyl_faces == 0, \
            f"Cylindrical faces: expected 0 (square bore), got {cyl_faces}"
    
        # All faces are planar
        assert plane_faces == 10, \
            f"Planar faces: expected 10, got {plane_faces}"
    
        # Bore center is hollow
        assert not result.val().isInside(center_point), \
            f"Bore center {center_point} should be hollow (outside solid)"
    
        # Wall confirmed by Y-line intersection: 2 end faces at X=14, Z=5 (in wall region)
        assert len(wall_line_faces) == 2, \
            f"Wall Y-line intersections: expected 2, got {len(wall_line_faces)}"
    
        # Bore is open: no face intersections at bore center along Y
        assert len(bore_line_faces) == 0, \
            f"Bore Y-line intersections: expected 0 (open bore), got {len(bore_line_faces)}"
    
        # Center of mass at geometric center of pipe
        com_f = cq.Shape.centerOfMass(result.val())
        assert abs(com_f.x - 0.0) < 0.1, \
            f"CoM X: expected 0.0, got {com_f.x:.4f}"
        assert abs(com_f.y - pipe_length / 2.0) < 0.1, \
            f"CoM Y: expected {pipe_length/2.0}, got {com_f.y:.4f}"
        assert abs(com_f.z - 0.0) < 0.1, \
            f"CoM Z: expected 0.0, got {com_f.z:.4f}"
    
        print("\n[Final verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00037494/gpt_generated.stl')
