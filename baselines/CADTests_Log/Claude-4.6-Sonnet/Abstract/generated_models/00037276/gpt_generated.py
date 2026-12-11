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
        R = 20.0   # large circle radius
        r = 8.0    # small circle radius
        # Center separation approximately equal to diameter of larger circle
        d = 2 * R  # = 40mm
    
        # Centers
        C1 = (0.0, 0.0)   # large circle center
        C2 = (d, 0.0)     # small circle center = (40, 0)
    
        # --- Step 1: Compute external tangent geometry ---
        # For external tangents: sin(alpha) = (R - r) / d
        sin_alpha = (R - r) / d
        cos_alpha = math.sqrt(1 - sin_alpha**2)
        alpha = math.asin(sin_alpha)
    
        print(f"[Step 1 - Geometry] R={R}, r={r}, d={d}")
        print(f"[Step 1 - Geometry] sin(alpha)={sin_alpha:.4f}, alpha={math.degrees(alpha):.4f} deg")
        print(f"[Step 1 - Geometry] cos(alpha)={cos_alpha:.4f}")
    
        # Tangent points on large circle (C1 at origin):
        # Top tangent point: perpendicular to tangent direction, rotated by alpha
        # The tangent line direction vector: (cos_alpha, sin_alpha) for top tangent
        # Normal to tangent (pointing inward to circle): (-sin_alpha, cos_alpha) rotated
        # Tangent point on large circle = C1 + R * normal_to_tangent
        # For external tangent (top): normal points in direction (sin_alpha, cos_alpha) rotated
    
        # Top tangent points:
        # On large circle: C1 + R*(-sin_alpha, cos_alpha) ... let me derive carefully
        # The external tangent line: both circles on same side
        # Direction of tangent line: (cos_alpha, sin_alpha) [going from left to right, slightly upward]
        # Wait - for top tangent going left to right:
        # Normal from C1 to tangent point (top): rotate (0,1) by -alpha = (sin_alpha, cos_alpha)
        # Tangent point on C1 (top): C1 + R*(sin_alpha, cos_alpha)
        # Tangent point on C2 (top): C2 + r*(sin_alpha, cos_alpha)
    
        # Top tangent points
        T1_top = (C1[0] + R * sin_alpha, C1[1] + R * cos_alpha)
        T2_top = (C2[0] + r * sin_alpha, C2[1] + r * cos_alpha)
    
        # Bottom tangent points (mirror of top)
        T1_bot = (C1[0] + R * sin_alpha, C1[1] - R * cos_alpha)
        T2_bot = (C2[0] + r * sin_alpha, C2[1] - r * cos_alpha)
    
        print(f"[Step 1 - Geometry] T1_top={T1_top}, T2_top={T2_top}")
        print(f"[Step 1 - Geometry] T1_bot={T1_bot}, T2_bot={T2_bot}")
    
        # Verify tangent points are on their circles
        dist_T1_top = math.sqrt((T1_top[0]-C1[0])**2 + (T1_top[1]-C1[1])**2)
        dist_T2_top = math.sqrt((T2_top[0]-C2[0])**2 + (T2_top[1]-C2[1])**2)
        print(f"[Step 1 - Geometry] dist T1_top from C1: {dist_T1_top:.4f} (expected {R})")
        print(f"[Step 1 - Geometry] dist T2_top from C2: {dist_T2_top:.4f} (expected {r})")
    
        # Verify the tangent line is actually tangent (perpendicular to radius at tangent point)
        # Line direction: T2_top - T1_top
        line_dir = (T2_top[0]-T1_top[0], T2_top[1]-T1_top[1])
        line_len = math.sqrt(line_dir[0]**2 + line_dir[1]**2)
        line_dir_norm = (line_dir[0]/line_len, line_dir[1]/line_len)
        # Radius direction at T1_top: T1_top - C1
        rad_dir_1 = (T1_top[0]-C1[0], T1_top[1]-C1[1])
        rad_len_1 = math.sqrt(rad_dir_1[0]**2 + rad_dir_1[1]**2)
        rad_dir_1_norm = (rad_dir_1[0]/rad_len_1, rad_dir_1[1]/rad_len_1)
        dot_product = line_dir_norm[0]*rad_dir_1_norm[0] + line_dir_norm[1]*rad_dir_1_norm[1]
        print(f"[Step 1 - Geometry] Dot product (should be ~0 for tangency): {dot_product:.6f}")
        print(f"[Step 1 - Geometry] {'PASS' if abs(dot_product) < 0.001 else 'MISMATCH: not tangent'}")
    
        # --- Step 2: Compute arc angles for the profile ---
        # Large circle arc: from T1_bot going counterclockwise (left side) to T1_top
        # The angle of T1_top from C1: atan2(T1_top[1]-C1[1], T1_top[0]-C1[0])
        angle_T1_top = math.atan2(T1_top[1]-C1[1], T1_top[0]-C1[0])
        angle_T1_bot = math.atan2(T1_bot[1]-C1[1], T1_bot[0]-C1[0])
        angle_T2_top = math.atan2(T2_top[1]-C2[1], T2_top[0]-C2[0])
        angle_T2_bot = math.atan2(T2_bot[1]-C2[1], T2_bot[0]-C2[0])
    
        print(f"[Step 2 - Angles] angle_T1_top={math.degrees(angle_T1_top):.2f} deg")
        print(f"[Step 2 - Angles] angle_T1_bot={math.degrees(angle_T1_bot):.2f} deg")
        print(f"[Step 2 - Angles] angle_T2_top={math.degrees(angle_T2_top):.2f} deg")
        print(f"[Step 2 - Angles] angle_T2_bot={math.degrees(angle_T2_bot):.2f} deg")
    
        # --- Step 3: Build the closed 2D profile using CadQuery ---
        # Strategy: Use Workplane 2D drawing
        # Profile goes: 
        #   Start at T1_top (top tangent point on large circle)
        #   -> Line to T2_top (top tangent point on small circle)
        #   -> Arc on small circle from T2_top to T2_bot (going right/clockwise when viewed from +Z)
        #   -> Line from T2_bot to T1_bot
        #   -> Arc on large circle from T1_bot to T1_top (going left/counterclockwise)
    
        # For the arcs, we need a midpoint on the arc to use threePointArc
        # Large circle arc midpoint (left side, at angle 180 deg from C1):
        arc_mid_large = (C1[0] - R, C1[1])  # leftmost point of large circle
        # Small circle arc midpoint (right side, at angle 0 deg from C2):
        arc_mid_small = (C2[0] + r, C2[1])  # rightmost point of small circle
    
        print(f"[Step 3 - Profile] arc_mid_large={arc_mid_large}")
        print(f"[Step 3 - Profile] arc_mid_small={arc_mid_small}")
    
        # Build the profile
        profile = (
            cq.Workplane("XY")
            .moveTo(T1_top[0], T1_top[1])
            .lineTo(T2_top[0], T2_top[1])
            .threePointArc((arc_mid_small[0], arc_mid_small[1]), (T2_bot[0], T2_bot[1]))
            .lineTo(T1_bot[0], T1_bot[1])
            .threePointArc((arc_mid_large[0], arc_mid_large[1]), (T1_top[0], T1_top[1]))
            .close()
        )
    
        # --- Debug: Step 3 ---
        wire_count = profile.wires().size()
        print(f"[Step 3 - Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 3 - Profile] {'PASS' if wire_count >= 1 else 'MISMATCH: no wires'}")
    
        # --- Step 4: Extrude the profile ---
        thickness = 5.0  # extrusion thickness in mm
        result = profile.extrude(thickness)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        print(f"[Step 4 - Extrude] BoundingBox: x=[{bb.xmin:.2f},{bb.xmax:.2f}] xlen={bb.xlen:.2f}")
        print(f"[Step 4 - Extrude] BoundingBox: y=[{bb.ymin:.2f},{bb.ymax:.2f}] ylen={bb.ylen:.2f}")
        print(f"[Step 4 - Extrude] BoundingBox: z=[{bb.zmin:.2f},{bb.zmax:.2f}] zlen={bb.zlen:.2f}")
    
        # Expected bounding box:
        # X: from -R to d+r = -20 to 48
        # Y: from -(R*cos_alpha) to +(R*cos_alpha) ... but arc goes to -R on left
        # Actually Y: from -R to +R = -20 to 20 (large circle extends to ±R in Y)
        expected_xlen = d + r + R  # 40 + 8 + 20 = 68
        expected_ylen = 2 * R      # 40 (large circle diameter)
        expected_zlen = thickness  # 5
    
        print(f"[Step 4 - Extrude] Expected xlen~{expected_xlen}, ylen~{expected_ylen}, zlen={expected_zlen}")
        print(f"[Step 4 - Extrude] Volume: {result.val().Volume():.2f}")
    
        # Approximate volume: area of profile * thickness
        # Area ≈ large semicircle + rectangle + small semicircle
        # = pi*R^2/2 + (d * 2*R*cos_alpha) + pi*r^2/2  (rough estimate)
        area_approx = math.pi*R**2/2 + d * 2*R*cos_alpha + math.pi*r**2/2
        vol_approx = area_approx * thickness
        print(f"[Step 4 - Extrude] Approx expected volume: {vol_approx:.2f}")
    
        face_count = result.faces().size()
        print(f"[Step 4 - Extrude] Face count: {face_count}")
        # Expected faces: top, bottom, 2 flat sides (from lines), 2 curved sides (from arcs) = 6
        print(f"[Step 4 - Extrude] {'PASS' if face_count == 6 else f'NOTE: face count is {face_count}'}")
    
        # --- Final object verification ---
        TOL = 0.5  # tolerance for bounding box checks
        bb = result.val().BoundingBox()
    
        # X extent: large circle left edge to small circle right edge
        assert bb.xmin < -R + TOL, f"xmin should be ~-{R}, got {bb.xmin:.3f}"
        assert bb.xmax > d + r - TOL, f"xmax should be ~{d+r}, got {bb.xmax:.3f}"
        assert abs(bb.xlen - (d + r + R)) < TOL, f"xlen expected ~{d+r+R}, got {bb.xlen:.3f}"
    
        # Y extent: large circle dominates, should be ~2*R
        assert abs(bb.ylen - 2*R) < TOL, f"ylen expected ~{2*R}, got {bb.ylen:.3f}"
    
        # Z extent: extrusion thickness
        assert abs(bb.zlen - thickness) < TOL, f"zlen expected {thickness}, got {bb.zlen:.3f}"
    
        # Volume should be positive and reasonable
        vol = result.val().Volume()
        assert vol > 0, f"Volume should be positive, got {vol}"
        # Volume should be between small estimate and large estimate
        vol_min = math.pi * r**2 * thickness  # at least the small circle extruded
        vol_max = (d + R + r) * 2 * R * thickness  # bounding box volume
        assert vol_min < vol < vol_max, f"Volume {vol:.2f} out of expected range [{vol_min:.2f}, {vol_max:.2f}]"
    
        # Face count: 6 faces (top, bottom, 2 flat, 2 curved)
        assert result.faces().size() == 6, f"Expected 6 faces, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (one for each arc)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Expected 2 cylindrical faces, got {cyl_faces}"
    
        # Planar faces: 4 (top, bottom, 2 flat sides)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 4, f"Expected 4 planar faces, got {plane_faces}"
    
        # Check the solid is valid (non-zero volume)
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Check symmetry: center of mass should be near y=0 (symmetric about X axis)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.y) < TOL, f"Center of mass Y should be ~0 (symmetric), got {com.y:.3f}"
    
        # Check center of mass X is between C1 and C2
        assert C1[0] < com.x < C2[0], f"Center of mass X={com.x:.3f} should be between {C1[0]} and {C2[0]}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] BBox: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")
        print(f"[Final Verification] Volume: {vol:.2f}")
        print(f"[Final Verification] Faces: {result.faces().size()}, Cylindrical: {cyl_faces}, Planar: {plane_faces}")
        print(f"[Final Verification] Center of mass: ({com.x:.2f}, {com.y:.2f}, {com.z:.2f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00037276/gpt_generated.stl')
