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
        W = 60.0        # larger side of rectangle (and longer side of trapezium)
        H = 30.0        # height of rectangle
        T_short = 30.0  # shorter parallel side of trapezium
        T_height = 30.0 # height of trapezium
        depth = 80.0    # extrusion depth
    
        # Combined profile vertices (2D, in XY plane):
        # Rectangle bottom-left -> bottom-right -> (shared edge top-right) ->
        # trapezium top-right -> top-left -> (shared edge top-left) -> close
        #
        # y=0:          (-W/2, 0) to (W/2, 0)          — bottom of rectangle
        # y=H:          (-W/2, H) to (W/2, H)           — top of rect / base of trap
        # y=H+T_height: (-T_short/2, H+T_height) to (T_short/2, H+T_height) — top of trap
    
        # --- Step 1: Build the 2D profile as a closed wire ---
        profile = (
            cq.Workplane("XY")
            .moveTo(-W/2, 0)
            .lineTo( W/2, 0)
            .lineTo( W/2, H)
            .lineTo( T_short/2, H + T_height)
            .lineTo(-T_short/2, H + T_height)
            .lineTo(-W/2, H)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        bb = wire.BoundingBox()
        print(f"[Step 1 - Profile wire] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Profile wire] Expected: xlen={W:.2f}, ylen={H+T_height:.2f}, zlen~0")
        print(f"[Step 1 - Profile wire] xlen PASS" if abs(bb.xlen - W) < 0.01 else f"[Step 1 - Profile wire] xlen MISMATCH: got {bb.xlen}")
        print(f"[Step 1 - Profile wire] ylen PASS" if abs(bb.ylen - (H + T_height)) < 0.01 else f"[Step 1 - Profile wire] ylen MISMATCH: got {bb.ylen}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen={W:.2f}, ylen={H+T_height:.2f}, zlen={depth:.2f}")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb2.xlen - W) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb2.ylen - (H+T_height)) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb2.zlen - depth) < 0.01 else 'MISMATCH'}")
    
        vol = result.val().Volume()
        # Volume = area of cross-section * depth
        # Area = rectangle area + trapezium area
        rect_area = W * H
        trap_area = 0.5 * (W + T_short) * T_height
        total_area = rect_area + trap_area
        expected_vol = total_area * depth
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # Expected faces: 
        # Front face (profile), back face (profile), 
        # bottom rect edge -> 1 face, right rect edge -> 1 face, 
        # right trap slant -> 1 face, top trap edge -> 1 face,
        # left trap slant -> 1 face, left rect edge -> 1 face
        # Total = 2 (front/back) + 6 (sides) = 8 faces
        print(f"[Step 2 - Extrude] Face count {'PASS' if face_count == 8 else 'MISMATCH (expected 8)'}")
    
        edge_count = result.edges().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result.val().BoundingBox()
    
        assert abs(bb_f.xlen - W) < TOL, f"X extent: expected {W}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - (H + T_height)) < TOL, f"Y extent: expected {H+T_height}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - depth) < TOL, f"Z extent: expected {depth}, got {bb_f.zlen}"
    
        # Volume check
        rect_area = W * H
        trap_area = 0.5 * (W + T_short) * T_height
        expected_vol = (rect_area + trap_area) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 8 faces (2 profile faces + 6 side faces from 6 edges of profile)
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # Check planar faces only (all faces should be planar for this prism)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 8, \
            f"Planar face count: expected 8, got {planar_faces}"
    
        # Check bottom face is at z=0
        assert abs(bb_f.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb_f.zmin}"
    
        # Check top face is at z=depth
        assert abs(bb_f.zmax - depth) < TOL, f"Z max: expected {depth}, got {bb_f.zmax}"
    
        # Check the profile is symmetric about x=0
        assert abs(bb_f.xmin + W/2) < TOL, f"X min: expected {-W/2}, got {bb_f.xmin}"
        assert abs(bb_f.xmax - W/2) < TOL, f"X max: expected {W/2}, got {bb_f.xmax}"
    
        # Check y extents
        assert abs(bb_f.ymin - 0.0) < TOL, f"Y min: expected 0.0, got {bb_f.ymin}"
        assert abs(bb_f.ymax - (H + T_height)) < TOL, f"Y max: expected {H+T_height}, got {bb_f.ymax}"
    
        # Verify the solid is not hollow (volume > 0)
        assert actual_vol > 0, "Volume should be positive"
    
        # Check that a point inside the rectangle portion is inside the solid
        rect_interior = (0, H/2, depth/2)
        assert result.val().isInside(rect_interior), \
            f"Point {rect_interior} should be inside the rectangular portion"
    
        # Check that a point inside the trapezium portion is inside the solid
        trap_interior = (0, H + T_height/2, depth/2)
        assert result.val().isInside(trap_interior), \
            f"Point {trap_interior} should be inside the trapezium portion"
    
        # Check that a point outside the trapezium (beyond its slanted edge) is NOT inside
        # At y = H + T_height/2, the trapezium width = W - (W - T_short)/2 = W/2 + T_short/2 = 45
        # So x=28 should be outside (half-width at mid-trap = (W + T_short)/4 = 22.5)
        outside_point = (28, H + T_height/2, depth/2)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the trapezium portion"
    
        print("[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681760/gpt_generated.stl')
