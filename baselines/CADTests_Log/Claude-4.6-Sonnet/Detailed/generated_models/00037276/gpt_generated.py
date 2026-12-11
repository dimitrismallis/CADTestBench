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
        d_large = 0.485133
        d_small = 0.157385
        r_large = d_large / 2.0   # 0.2425665
        r_small = d_small / 2.0   # 0.0786925
        total_length = 0.993343
        extrude_width = 0.243343
    
        # Center separation = total_length - r_large - r_small
        center_sep = total_length - r_large - r_small
        print(f"[Params] r_large={r_large:.6f}, r_small={r_small:.6f}")
        print(f"[Params] center_sep={center_sep:.6f}")
        print(f"[Params] total_length check: {r_large + center_sep + r_small:.6f} (expected {total_length:.6f})")
    
        # Large circle center at (0, 0), small circle center at (center_sep, 0)
        cx1, cy1 = 0.0, 0.0
        cx2, cy2 = center_sep, 0.0
    
        # --- External tangent geometry ---
        # For external tangent of two circles C1=(0,0),r1 and C2=(d,0),r2 (r1>r2):
        # Normal to tangent line: n = (sin_alpha, ±cos_alpha)
        # where sin_alpha = (r1 - r2) / d
        # Tangent point on Ci: Ci + ri * n
        d = center_sep
        sin_alpha = (r_large - r_small) / d
        alpha = math.asin(sin_alpha)
        cos_alpha = math.cos(alpha)
    
        print(f"[Tangent] sin_alpha={sin_alpha:.6f}, alpha={math.degrees(alpha):.4f} deg")
    
        # Upper tangent: normal n = (sin_alpha, cos_alpha)
        tp1_large_x = cx1 + r_large * sin_alpha
        tp1_large_y = cy1 + r_large * cos_alpha
        tp1_small_x = cx2 + r_small * sin_alpha
        tp1_small_y = cy2 + r_small * cos_alpha
    
        # Lower tangent: normal n = (sin_alpha, -cos_alpha)
        tp2_large_x = cx1 + r_large * sin_alpha
        tp2_large_y = cy1 - r_large * cos_alpha
        tp2_small_x = cx2 + r_small * sin_alpha
        tp2_small_y = cy2 - r_small * cos_alpha
    
        print(f"[Tangent] Upper: large=({tp1_large_x:.6f}, {tp1_large_y:.6f}), small=({tp1_small_x:.6f}, {tp1_small_y:.6f})")
        print(f"[Tangent] Lower: large=({tp2_large_x:.6f}, {tp2_large_y:.6f}), small=({tp2_small_x:.6f}, {tp2_small_y:.6f})")
    
        # Verify tangent points are on circles
        dist_tp1_large = math.sqrt((tp1_large_x - cx1)**2 + (tp1_large_y - cy1)**2)
        dist_tp1_small = math.sqrt((tp1_small_x - cx2)**2 + (tp1_small_y - cy2)**2)
        print(f"[Tangent] dist tp1 from large center: {dist_tp1_large:.6f} (expected {r_large:.6f})")
        print(f"[Tangent] dist tp1 from small center: {dist_tp1_small:.6f} (expected {r_small:.6f})")
    
        # Verify tangent line perpendicularity to radii
        tx = tp1_small_x - tp1_large_x
        ty = tp1_small_y - tp1_large_y
        dot_large = tx * (tp1_large_x - cx1) + ty * (tp1_large_y - cy1)
        dot_small = tx * (tp1_small_x - cx2) + ty * (tp1_small_y - cy2)
        print(f"[Tangent] Perpendicularity: dot_large={dot_large:.8f}, dot_small={dot_small:.8f} (both ~0)")
        print(f"[Tangent] Perpendicularity {'PASS' if abs(dot_large) < 1e-6 and abs(dot_small) < 1e-6 else 'MISMATCH'}")
    
        # Arc midpoints
        # Large circle arc: from tp1_large, going CCW (left/up/around) through (-r_large, 0), to tp2_large
        # This arc is > 180 degrees (reflex arc), passing through top (0, r_large) and left (-r_large, 0)
        mid_large_x = cx1 - r_large   # leftmost point of large circle
        mid_large_y = cy1
        # Small circle arc: from tp2_small, going CCW through (cx2+r_small, 0), to tp1_small
        # This arc is < 180 degrees
        mid_small_x = cx2 + r_small   # rightmost point of small circle
        mid_small_y = cy2
    
        print(f"[Arc] Large arc midpoint: ({mid_large_x:.6f}, {mid_large_y:.6f})")
        print(f"[Arc] Small arc midpoint: ({mid_small_x:.6f}, {mid_small_y:.6f})")
    
        # Expected bounding box values
        # The large arc passes through (0, r_large) — the topmost point of the large circle
        # So ymax = r_large, ymin = -r_large, ylen = d_large
        expected_xmin = cx1 - r_large          # leftmost point of large arc
        expected_xmax = cx2 + r_small          # rightmost point of small arc
        expected_xlen = expected_xmax - expected_xmin   # = total_length
        expected_ylen = d_large                # = 2 * r_large (arc passes through top of large circle)
    
        print(f"[Expected] xlen={expected_xlen:.6f} (total_length={total_length:.6f})")
        print(f"[Expected] ylen={expected_ylen:.6f} (= d_large, arc passes through top of large circle)")
    
        # --- Step 1: Build the closed wire profile ---
        # Traversal:
        # 1. Start at upper tangent point on large circle (tp1_large)
        # 2. Arc CCW through (-r_large, 0) to lower tangent point on large circle (tp2_large)
        #    [This arc goes: up through (0,r_large), left through (-r_large,0), down to tp2_large]
        # 3. Line to lower tangent point on small circle (tp2_small)
        # 4. Arc CCW through (cx2+r_small, 0) to upper tangent point on small circle (tp1_small)
        # 5. Close (line back to tp1_large)
        result_wire = (
            cq.Workplane("XY")
            .moveTo(tp1_large_x, tp1_large_y)
            .threePointArc((mid_large_x, mid_large_y), (tp2_large_x, tp2_large_y))
            .lineTo(tp2_small_x, tp2_small_y)
            .threePointArc((mid_small_x, mid_small_y), (tp1_small_x, tp1_small_y))
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_bb = result_wire.val().BoundingBox()
        print(f"[Step 1 - Wire] BoundingBox: x=[{wire_bb.xmin:.6f}, {wire_bb.xmax:.6f}], y=[{wire_bb.ymin:.6f}, {wire_bb.ymax:.6f}]")
        print(f"[Step 1 - Wire] xlen={wire_bb.xlen:.6f} (expected {expected_xlen:.6f})")
        print(f"[Step 1 - Wire] ylen={wire_bb.ylen:.6f} (expected {expected_ylen:.6f})")
        print(f"[Step 1 - Wire] xlen {'PASS' if abs(wire_bb.xlen - expected_xlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Wire] ylen {'PASS' if abs(wire_bb.ylen - expected_ylen) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Extrude the profile ---
        # .extrude() goes from z=0 upward to z=extrude_width
        result = result_wire.extrude(extrude_width)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_count = result.faces("%Cylinder").size()
        plane_count = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}")
        print(f"[Step 2 - Extrude] Face count: {face_count} (cyl={cyl_count}, plane={plane_count})")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb.xlen - expected_xlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb.ylen - expected_ylen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb.zlen - extrude_width) < 0.001 else 'MISMATCH'}")
    
        # Volume sanity bounds
        min_vol = math.pi * r_small**2 * extrude_width   # at least the small full circle extruded
        max_vol = expected_xlen * expected_ylen * extrude_width
        print(f"[Step 2 - Extrude] Volume sanity: {min_vol:.6f} < {vol:.6f} < {max_vol:.6f}")
        print(f"[Step 2 - Extrude] Volume sanity {'PASS' if min_vol < vol < max_vol else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.005
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box X checks
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X length: expected {expected_xlen:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.xmin - expected_xmin) < TOL, \
            f"xmin: expected {expected_xmin:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.xmax - expected_xmax) < TOL, \
            f"xmax: expected {expected_xmax:.6f}, got {bb.xmax:.6f}"
    
        # Bounding box Y checks: arc passes through top of large circle → ylen = d_large
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y length: expected {expected_ylen:.6f} (d_large), got {bb.ylen:.6f}"
        assert abs(bb.ymin - (-r_large)) < TOL, \
            f"ymin: expected {-r_large:.6f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - r_large) < TOL, \
            f"ymax: expected {r_large:.6f}, got {bb.ymax:.6f}"
    
        # Bounding box Z checks: extrusion from z=0 to z=extrude_width
        assert abs(bb.zlen - extrude_width) < TOL, \
            f"Z length: expected {extrude_width:.6f}, got {bb.zlen:.6f}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - extrude_width) < TOL, \
            f"zmax: expected {extrude_width:.6f}, got {bb.zmax:.6f}"
    
        # Volume checks
        assert vol > 0, f"Volume should be positive, got {vol}"
        bbox_vol = bb.xlen * bb.ylen * bb.zlen
        assert vol < bbox_vol, \
            f"Volume {vol:.6f} should be less than bbox volume {bbox_vol:.6f}"
        assert vol > min_vol, \
            f"Volume {vol:.6f} should be greater than min estimate {min_vol:.6f}"
        assert vol > 0.3 * bbox_vol, \
            f"Volume {vol:.6f} seems too small vs bbox {bbox_vol:.6f} (ratio={vol/bbox_vol:.3f})"
    
        # Face counts: 2 cylindrical (arc sides) + 4 planar (top, bottom, 2 tangent sides) = 6
        face_count = result.faces().size()
        assert face_count == 6, f"Expected 6 faces, got {face_count}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Expected 2 cylindrical faces, got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 4, f"Expected 4 planar faces, got {plane_faces}"
    
        # Symmetry: center of mass should be at y=0 (symmetric about XZ plane)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.y) < TOL, \
            f"Center of mass y should be ~0 (symmetric), got {com.y:.6f}"
    
        # Containment checks at z_mid
        z_mid = extrude_width / 2.0
        # Large circle center should be inside
        assert result.val().isInside((0.0, 0.0, z_mid)), \
            "Shape should contain the large circle center"
        # Small circle center should be inside
        assert result.val().isInside((cx2, 0.0, z_mid)), \
            f"Shape should contain the small circle center ({cx2:.4f}, 0, {z_mid:.4f})"
        # Point far outside in X should not be inside
        assert not result.val().isInside((total_length + 0.1, 0.0, z_mid)), \
            "Shape should NOT contain point far outside in +X"
        # Point far outside in Y should not be inside
        assert not result.val().isInside((0.0, r_large + 0.1, z_mid)), \
            "Shape should NOT contain point far outside in +Y"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] BoundingBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"[Final] Volume: {vol:.6f}")
        print(f"[Final] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00037276/gpt_generated.stl')
