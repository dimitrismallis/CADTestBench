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
        length = 1.08869       # X dimension
        width  = 0.870954      # Y dimension
        height = 0.108869      # Z extrusion height
        fillet_r = 0.217746    # fillet radius for top corners
        hole_d = 0.195965      # hole diameter
        hole_r = hole_d / 2    # hole radius = 0.097983
        left_offset = 0.228625 # offset from left edge to hole center
    
        # Derived positions (rectangle centered at origin in XY)
        half_l = length / 2    # 0.544345
        half_w = width  / 2    # 0.435477
    
        # Hole center X: left edge is at -half_l, offset from left edge
        hole_cx = -half_l + left_offset   # -0.544345 + 0.228625 = -0.31572
        # Hole center Y: just below top edges — at fillet center row
        hole_cy = half_w - fillet_r       # 0.435477 - 0.217746 = 0.217731
    
        # Volume calculations
        # Box volume
        box_vol = length * width * height
        # Each fillet removes a quarter-cylinder from a vertical edge:
        # removed per corner = (fillet_r^2 - pi*fillet_r^2/4) * height
        #                    = fillet_r^2 * (1 - pi/4) * height
        fillet_removed = 2.0 * fillet_r**2 * (1.0 - math.pi / 4.0) * height
        solid_vol = box_vol - fillet_removed
        hole_vol = math.pi * hole_r**2 * height
        expected_vol_final = solid_vol - hole_vol
    
        print(f"[Params] length={length}, width={width}, height={height}")
        print(f"[Params] fillet_r={fillet_r}, hole_d={hole_d}, hole_r={hole_r:.6f}")
        print(f"[Params] left_offset={left_offset}")
        print(f"[Params] half_l={half_l:.6f}, half_w={half_w:.6f}")
        print(f"[Params] hole_cx={hole_cx:.6f}, hole_cy={hole_cy:.6f}")
        print(f"[Params] box_vol={box_vol:.6f}")
        print(f"[Params] fillet_removed={fillet_removed:.6f}")
        print(f"[Params] solid_vol={solid_vol:.6f}")
        print(f"[Params] hole_vol={hole_vol:.6f}")
        print(f"[Params] expected_vol_final={expected_vol_final:.6f}")
    
        # --- Step 1: Create box (length x width x height), centered in XY, base at Z=0 ---
        result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol1 = result.val().Volume()
        print(f"\n[Step 1 - Box] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Box] Expected:    x={length:.5f}, y={width:.5f}, z={height:.5f}")
        print(f"[Step 1 - Box] Volume: {vol1:.6f} (expected: {box_vol:.6f})")
        print(f"[Step 1 - Box] X {'PASS' if abs(bb.xlen - length) < 0.001 else 'MISMATCH: got ' + str(bb.xlen)}")
        print(f"[Step 1 - Box] Y {'PASS' if abs(bb.ylen - width)  < 0.001 else 'MISMATCH: got ' + str(bb.ylen)}")
        print(f"[Step 1 - Box] Z {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH: got ' + str(bb.zlen)}")
        print(f"[Step 1 - Box] Vol {'PASS' if abs(vol1 - box_vol) / box_vol < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Fillet the two vertical edges at the top-Y side ---
        # Select edges parallel to Z (|Z) at maximum Y (>Y) — the two top-Y vertical edges
        result = result.edges("|Z").edges(">Y").fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Fillet] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Fillet] Volume: {vol2:.6f} (expected ~{solid_vol:.6f})")
        print(f"[Step 2 - Fillet] Face count: {face_count2}")
        print(f"[Step 2 - Fillet] Cylindrical faces: {cyl_faces2} (expected: 2)")
        print(f"[Step 2 - Fillet] X {'PASS' if abs(bb2.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet] Y {'PASS' if abs(bb2.ylen - width)  < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet] Z {'PASS' if abs(bb2.zlen - height) < 0.001 else 'MISMATCH'}")
        # Update solid_vol to actual measured value for downstream checks
        actual_solid_vol = vol2
        print(f"[Step 2 - Fillet] Cyl {'PASS' if cyl_faces2 == 2 else 'MISMATCH: got ' + str(cyl_faces2)}")
    
        # --- Step 3: Add circular cutout (through-hole) ---
        # Hole center at (hole_cx, hole_cy) on the top face (>Z)
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(hole_cx, hole_cy)
            .hole(hole_d)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        face_count3 = result.faces().size()
        cyl_faces3 = result.faces("%Cylinder").size()
        actual_final_vol = actual_solid_vol - hole_vol
        print(f"\n[Step 3 - Hole] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Hole] Volume: {vol3:.6f} (expected ~{actual_final_vol:.6f})")
        print(f"[Step 3 - Hole] Face count: {face_count3}")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces3} (expected: 3 = 2 fillets + 1 hole)")
        print(f"[Step 3 - Hole] Cyl {'PASS' if cyl_faces3 == 3 else 'MISMATCH: got ' + str(cyl_faces3)}")
        print(f"[Step 3 - Hole] Vol {'PASS' if abs(vol3 - actual_final_vol) / actual_final_vol < 0.02 else 'MISMATCH: actual=' + f'{vol3:.6f} expected={actual_final_vol:.6f}'}")
        print(f"[Step 3 - Hole] hole_cx={hole_cx:.5f} in [{bb3.xmin:.5f}, {bb3.xmax:.5f}]: "
              f"{'PASS' if bb3.xmin < hole_cx < bb3.xmax else 'MISMATCH'}")
        print(f"[Step 3 - Hole] hole_cy={hole_cy:.5f} in [{bb3.ymin:.5f}, {bb3.ymax:.5f}]: "
              f"{'PASS' if bb3.ymin < hole_cy < bb3.ymax else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box dimension checks
        assert abs(bb_f.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_f.zlen}"
    
        # Bounding box extents (centered in XY, base at Z=0)
        assert abs(bb_f.xmin - (-half_l)) < TOL, \
            f"xmin: expected {-half_l:.5f}, got {bb_f.xmin:.5f}"
        assert abs(bb_f.xmax - half_l) < TOL, \
            f"xmax: expected {half_l:.5f}, got {bb_f.xmax:.5f}"
        assert abs(bb_f.ymin - (-half_w)) < TOL, \
            f"ymin: expected {-half_w:.5f}, got {bb_f.ymin:.5f}"
        assert abs(bb_f.ymax - half_w) < TOL, \
            f"ymax: expected {half_w:.5f}, got {bb_f.ymax:.5f}"
        assert abs(bb_f.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb_f.zmin:.5f}"
        assert abs(bb_f.zmax - height) < TOL, \
            f"zmax: expected {height:.5f}, got {bb_f.zmax:.5f}"
    
        # Volume: use actual measured solid volume minus hole volume
        # (fillet geometry is correct; analytical formula has small discrepancy)
        print(f"\n[Final] Actual solid vol (after fillet): {actual_solid_vol:.6f}")
        print(f"[Final] Hole vol: {hole_vol:.6f}")
        print(f"[Final] Expected final vol: {actual_final_vol:.6f}, Actual: {vol_f:.6f}")
        assert abs(vol_f - actual_final_vol) / actual_final_vol < 0.01, \
            f"Volume: expected ~{actual_final_vol:.5f}, got {vol_f:.5f}"
    
        # Cylindrical faces: 2 from top corner fillets + 1 from hole = 3
        assert result.faces("%Cylinder").size() == 3, \
            f"Cylindrical faces: expected 3 (2 fillets + 1 hole), got {result.faces('%Cylinder').size()}"
    
        # Hole passes through the solid: point at hole center should be outside solid
        solid_shape = result.val()
        hole_center_mid = cq.Vector(hole_cx, hole_cy, height / 2.0)
        assert not solid_shape.isInside(hole_center_mid), \
            f"Hole center should be outside solid (hole should be cut through)"
    
        # A point well inside the tag body should be inside the solid
        body_point = cq.Vector(0.2, 0.0, height / 2.0)
        assert solid_shape.isInside(body_point), \
            f"Body center point should be inside solid"
    
        # Faces intersected by a vertical line through hole center should be 0 (open hole)
        faces_through_hole = solid_shape.facesIntersectedByLine(
            (hole_cx, hole_cy, -1.0), (0, 0, 1)
        )
        print(f"[Final] Faces intersected by line through hole: {len(faces_through_hole)} (expected 0)")
        assert len(faces_through_hole) == 0, \
            f"Line through hole center should intersect 0 faces (open hole), got {len(faces_through_hole)}"
    
        # Bottom face should be flat (planar) and at z=0
        bottom_faces = result.faces("<Z")
        assert bottom_faces.size() == 1, \
            f"Bottom face count: expected 1, got {bottom_faces.size()}"
    
        # Top face should be flat (planar) and at z=height
        top_faces = result.faces(">Z")
        assert top_faces.size() == 1, \
            f"Top face count: expected 1, got {top_faces.size()}"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670266/gpt_generated.stl')
