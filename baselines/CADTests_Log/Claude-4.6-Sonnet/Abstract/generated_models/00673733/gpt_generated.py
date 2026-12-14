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
        large_radius = 20.0    # outer circle radius
        small_radius = 16.0    # inner circle radius (cutout)
        offset_x = 8.0         # horizontal offset of inner circle
        extrude_depth = 5.0    # extrusion depth
    
        # --- Step 1: Create the crescent sketch using Sketch API ---
        # Large circle centered at origin, subtract smaller circle offset in X
        # The crescent spans:
        #   Y: -large_radius to +large_radius (full outer diameter)
        #   X: -large_radius to the rightmost point of the crescent
        #      (where outer and inner circles intersect)
        crescent_sketch = (
            cq.Sketch()
            .circle(large_radius)                          # outer circle (additive)
            .push([(offset_x, 0)])                         # push offset point
            .circle(small_radius, mode="s")                # subtract inner circle
            .reset()
        )
    
        # --- Debug: Step 1 ---
        # Extrude a thin version to inspect the sketch geometry
        test_wp = cq.Workplane("XY").placeSketch(crescent_sketch).extrude(0.1)
        bb_test = test_wp.val().BoundingBox()
    
        # The crescent's right boundary is where the two circles intersect.
        # Intersection of x^2+y^2=R_large^2 and (x-offset)^2+y^2=R_small^2:
        # x = (R_large^2 - R_small^2 + offset^2) / (2*offset)
        x_intersect = (large_radius**2 - small_radius**2 + offset_x**2) / (2 * offset_x)
        expected_xmax = x_intersect   # crescent right boundary
        expected_xmin = -large_radius  # crescent left boundary
        expected_xlen = expected_xmax - expected_xmin
        expected_ylen = 2 * large_radius  # full outer diameter in Y
    
        print(f"[Step 1 - Crescent Sketch] BoundingBox (thin extrude): "
              f"x=[{bb_test.xmin:.2f}, {bb_test.xmax:.2f}] xlen={bb_test.xlen:.2f}, "
              f"y=[{bb_test.ymin:.2f}, {bb_test.ymax:.2f}] ylen={bb_test.ylen:.2f}, "
              f"z=[{bb_test.zmin:.2f}, {bb_test.zmax:.2f}] zlen={bb_test.zlen:.2f}")
        print(f"[Step 1 - Crescent Sketch] Expected: xmin~{expected_xmin:.2f}, xmax~{expected_xmax:.2f}, "
              f"xlen~{expected_xlen:.2f}, ylen~{expected_ylen:.2f}")
        print(f"[Step 1 - Crescent Sketch] Faces: {test_wp.faces().size()} "
              f"(expected: 4 — top, bottom, outer arc, inner arc)")
        print(f"[Step 1 - Crescent Sketch] Edges: {test_wp.edges().size()} "
              f"(expected: 6 — 2 circular arcs top + 2 circular arcs bottom + 2 joining edges)")
    
        xmin_ok = abs(bb_test.xmin - expected_xmin) < 0.5
        xmax_ok = abs(bb_test.xmax - expected_xmax) < 0.5
        ylen_ok = abs(bb_test.ylen - expected_ylen) < 0.5
        face_ok = test_wp.faces().size() == 4
        print(f"[Step 1 - Crescent Sketch] xmin check: {'PASS' if xmin_ok else 'MISMATCH'}")
        print(f"[Step 1 - Crescent Sketch] xmax check: {'PASS' if xmax_ok else 'MISMATCH'}")
        print(f"[Step 1 - Crescent Sketch] ylen check: {'PASS' if ylen_ok else 'MISMATCH'}")
        print(f"[Step 1 - Crescent Sketch] face count check: {'PASS' if face_ok else 'MISMATCH'}")
    
        # --- Step 2: Extrude the crescent sketch to full depth ---
        result = cq.Workplane("XY").placeSketch(crescent_sketch).extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Compute expected volume analytically:
        # Area of crescent = Area of large circle - Area of intersection of two circles
        # Intersection area of two circles with radii R, r and center distance d:
        # A = R^2 * arccos((d^2+R^2-r^2)/(2dR)) + r^2 * arccos((d^2+r^2-R^2)/(2dr))
        #     - 0.5*sqrt((-d+R+r)*(d+R-r)*(d-R+r)*(d+R+r))
        R = large_radius
        r = small_radius
        d = offset_x
        # Check if circles actually intersect (they should)
        cos_alpha = (d**2 + R**2 - r**2) / (2 * d * R)
        cos_beta  = (d**2 + r**2 - R**2) / (2 * d * r)
        intersection_area = (R**2 * math.acos(cos_alpha)
                             + r**2 * math.acos(cos_beta)
                             - 0.5 * math.sqrt((-d+R+r)*(d+R-r)*(d-R+r)*(d+R+r)))
        crescent_area = math.pi * R**2 - intersection_area
        expected_vol = crescent_area * extrude_depth
    
        print(f"\n[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.2f}, {bb.xmax:.2f}] xlen={bb.xlen:.2f}, "
              f"y=[{bb.ymin:.2f}, {bb.ymax:.2f}] ylen={bb.ylen:.2f}, "
              f"z=[{bb.zmin:.2f}, {bb.zmax:.2f}] zlen={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 4)")
        print(f"[Step 2 - Extrude] Edges: {result.edges().size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Z extent: {bb.zlen:.2f} (expected: {extrude_depth:.2f})")
    
        z_ok = abs(bb.zlen - extrude_depth) < 0.01
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.02  # within 2%
        face_ok2 = result.faces().size() == 4
        edge_ok = result.edges().size() == 6
        print(f"[Step 2 - Extrude] Z check: {'PASS' if z_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume check: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Face count check: {'PASS' if face_ok2 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Edge count check: {'PASS' if edge_ok else 'MISMATCH'}")
    
        # --- Step 3: Verify crescent shape properties ---
        # Point deep inside the subtracted (inner circle) region — should be OUTSIDE crescent
        # Inner circle center is at (offset_x, 0), so (offset_x + small_radius*0.4, 0, mid_z)
        # is well inside the inner circle and outside the crescent
        mid_z = extrude_depth / 2
        test_point_outside = (offset_x + small_radius * 0.4, 0, mid_z)
        # Point on the left horn of the crescent — should be INSIDE crescent
        test_point_inside = (-large_radius * 0.6, 0, mid_z)
        # Point at the very center of the large circle — should be OUTSIDE (cut by inner circle)
        test_point_center = (0.0, 0.0, mid_z)
    
        solid_shape = result.val()
        is_outside = not solid_shape.isInside(test_point_outside)
        is_inside  = solid_shape.isInside(test_point_inside)
        is_center_outside = not solid_shape.isInside(test_point_center)
    
        print(f"\n[Step 3 - Shape Check] Point {test_point_outside} should be OUTSIDE crescent: "
              f"{'PASS' if is_outside else 'MISMATCH - point is inside!'}")
        print(f"[Step 3 - Shape Check] Point {test_point_inside} should be INSIDE crescent: "
              f"{'PASS' if is_inside else 'MISMATCH - point is outside!'}")
        print(f"[Step 3 - Shape Check] Center point {test_point_center} should be OUTSIDE crescent: "
              f"{'PASS' if is_center_outside else 'MISMATCH - center is inside!'}")
    
        # --- Debug: Face type breakdown ---
        cyl_faces   = result.faces("%Cylinder").size()
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Step 3 - Face Types] Cylindrical faces: {cyl_faces} (expected: 2 — outer arc + inner arc)")
        print(f"[Step 3 - Face Types] Planar faces: {planar_faces} (expected: 2 — top + bottom)")
        print(f"[Step 3 - Face Types] Cylindrical check: {'PASS' if cyl_faces == 2 else 'MISMATCH'}")
        print(f"[Step 3 - Face Types] Planar check: {'PASS' if planar_faces == 2 else 'MISMATCH'}")
    
        # --- Debug: Center of mass ---
        com = cq.Shape.centerOfMass(solid_shape)
        print(f"\n[Step 3 - Center of Mass] CoM = ({com.x:.2f}, {com.y:.2f}, {com.z:.2f})")
        print(f"[Step 3 - Center of Mass] Expected: x < 0 (crescent leans left), y~0, z~{mid_z:.2f}")
        com_ok = com.x < 0 and abs(com.y) < 1.0 and abs(com.z - mid_z) < 0.5
        print(f"[Step 3 - Center of Mass] {'PASS' if com_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5  # geometric tolerance in mm
    
        # 1. Z extent = extrude_depth
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.zlen - extrude_depth) < 0.01, \
            f"Z extent: expected {extrude_depth}, got {bb_final.zlen}"
    
        # 2. Z base at 0, top at extrude_depth
        assert abs(bb_final.zmin) < 0.01, \
            f"Z min: expected 0, got {bb_final.zmin}"
        assert abs(bb_final.zmax - extrude_depth) < 0.01, \
            f"Z max: expected {extrude_depth}, got {bb_final.zmax}"
    
        # 3. Y extent = full outer diameter
        assert abs(bb_final.ylen - 2 * large_radius) < TOL, \
            f"Y extent: expected {2*large_radius}, got {bb_final.ylen}"
    
        # 4. X min = -large_radius (leftmost point of outer circle)
        assert abs(bb_final.xmin - (-large_radius)) < TOL, \
            f"X min: expected {-large_radius}, got {bb_final.xmin}"
    
        # 5. X max = intersection point (crescent right boundary)
        assert abs(bb_final.xmax - x_intersect) < TOL, \
            f"X max: expected ~{x_intersect:.2f}, got {bb_final.xmax}"
    
        # 6. Volume matches analytical crescent area * depth (within 2%)
        vol_final = result.val().Volume()
        assert abs(vol_final - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected {expected_vol:.2f}, got {vol_final:.2f}"
    
        # 7. Volume less than full disk (crescent is a subset)
        full_disk_vol = math.pi * large_radius**2 * extrude_depth
        assert vol_final < full_disk_vol, \
            f"Volume should be less than full disk ({full_disk_vol:.2f}), got {vol_final:.2f}"
    
        # 8. Exactly 4 faces total (top, bottom, outer arc, inner arc)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # 9. Exactly 2 cylindrical faces (outer arc + inner arc)
        assert cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # 10. Exactly 2 planar faces (top + bottom)
        assert planar_faces == 2, \
            f"Planar faces: expected 2, got {planar_faces}"
    
        # 11. Exactly 6 edges
        assert result.edges().size() == 6, \
            f"Edge count: expected 6, got {result.edges().size()}"
    
        # 12. Point in cutout region is outside the solid
        assert not solid_shape.isInside(test_point_outside), \
            f"Point {test_point_outside} should be outside the crescent (in cutout region)"
    
        # 13. Point on left horn is inside the solid
        assert solid_shape.isInside(test_point_inside), \
            f"Point {test_point_inside} should be inside the crescent"
    
        # 14. Center of mass: x < 0 (crescent leans left), y ≈ 0, z ≈ mid_z
        com_final = cq.Shape.centerOfMass(solid_shape)
        assert com_final.x < 0, \
            f"CoM x: expected < 0 (crescent leans left), got {com_final.x:.2f}"
        assert abs(com_final.y) < 1.0, \
            f"CoM y: expected ~0 (symmetric about X axis), got {com_final.y:.2f}"
        assert abs(com_final.z - mid_z) < 0.5, \
            f"CoM z: expected ~{mid_z}, got {com_final.z:.2f}"
    
        print("\n[Final Verification] All assertions PASSED!")
        print(f"[Final Verification] Crescent moon: R_outer={large_radius}, R_inner={small_radius}, "
              f"offset={offset_x}, depth={extrude_depth}")
        print(f"[Final Verification] Volume={vol_final:.2f} mm³ (analytical={expected_vol:.2f} mm³)")
        print(f"[Final Verification] BBox={bb_final.xlen:.2f}x{bb_final.ylen:.2f}x{bb_final.zlen:.2f} mm")
        print(f"[Final Verification] Center of mass: ({com_final.x:.2f}, {com_final.y:.2f}, {com_final.z:.2f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00673733/gpt_generated.stl')
