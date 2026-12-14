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
        horiz_width  = 20.0   # total width of horizontal leg (X direction)
        vert_height  = 20.0   # total height of vertical leg (Y direction)
        thickness    = 8.0    # thickness of each leg (both legs same thickness)
        extrude_depth = 8.0   # extrusion depth (Z direction)
    
        # --- Step 1: Draw the L-shaped 2D profile ---
        # Profile points (counter-clockwise from bottom-left):
        #   (0,0) -> (horiz_width, 0) -> (horiz_width, thickness)
        #   -> (thickness, thickness) -> (thickness, vert_height)
        #   -> (0, vert_height) -> close
        #
        #   Y
        #   ^
        #   |  (0,20)---(8,20)
        #   |    |        |
        #   |    |        |
        #   |    |      (8,8)---(20,8)
        #   |    |                |
        #   |  (0,0)-----------(20,0)
        #   +-----------------------> X
    
        l_profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(horiz_width, 0)
            .lineTo(horiz_width, thickness)
            .lineTo(thickness, thickness)
            .lineTo(thickness, vert_height)
            .lineTo(0, vert_height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = l_profile.val()
        print(f"[Step 1 - L Profile] Wire type: {type(wire).__name__}")
        bb = wire.BoundingBox()
        print(f"[Step 1 - L Profile] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - L Profile] Expected: xlen=20, ylen=20, zlen~0")
        print(f"[Step 1 - L Profile] {'PASS' if abs(bb.xlen - 20) < 0.01 and abs(bb.ylen - 20) < 0.01 else 'MISMATCH: profile dimensions wrong'}")
    
        # --- Step 2: Extrude the L-profile to create 3D bracket ---
        result = l_profile.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen=20, ylen=20, zlen=8")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - 20) < 0.01 and abs(bb.ylen - 20) < 0.01 and abs(bb.zlen - 8) < 0.01 else 'MISMATCH: extrude dimensions wrong'}")
    
        # Volume of L-shape = (horiz_width * thickness + (vert_height - thickness) * thickness) * extrude_depth
        # = (20*8 + 12*8) * 8 = (160 + 96) * 8 = 256 * 8 = 2048
        expected_vol = (horiz_width * thickness + (vert_height - thickness) * thickness) * extrude_depth
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] {'PASS' if abs(actual_vol - expected_vol) < 0.1 else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 8 for L-shape extrusion)")
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 8 else 'MISMATCH: face count wrong'}")
    
        # --- Debug: Step 2 - Face details ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 8 — all faces are planar)")
    
        # Check top and bottom faces
        top_face_count = result.faces(">Z").size()
        bot_face_count = result.faces("<Z").size()
        print(f"[Step 2 - Extrude] Top faces (>Z): {top_face_count}")
        print(f"[Step 2 - Extrude] Bottom faces (<Z): {bot_face_count}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - horiz_width) < TOL, \
            f"X extent: expected {horiz_width}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - vert_height) < TOL, \
            f"Y extent: expected {vert_height}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth}, got {bb.zlen:.4f}"
    
        # Volume check
        expected_vol = (horiz_width * thickness + (vert_height - thickness) * thickness) * extrude_depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: L-extrusion has 8 planar faces
        # (2 L-shaped faces top/bottom + 6 rectangular side faces)
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # All faces should be planar (no curves)
        assert result.faces("%Plane").size() == 8, \
            f"Planar face count: expected 8, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces (no holes)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Z extents: bottom at z=0, top at z=extrude_depth
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin:.4f}"
        assert abs(bb.zmax - extrude_depth) < TOL, \
            f"Z max: expected {extrude_depth}, got {bb.zmax:.4f}"
    
        # X extents: from 0 to horiz_width
        assert abs(bb.xmin - 0.0) < TOL, \
            f"X min: expected 0.0, got {bb.xmin:.4f}"
        assert abs(bb.xmax - horiz_width) < TOL, \
            f"X max: expected {horiz_width}, got {bb.xmax:.4f}"
    
        # Y extents: from 0 to vert_height
        assert abs(bb.ymin - 0.0) < TOL, \
            f"Y min: expected 0.0, got {bb.ymin:.4f}"
        assert abs(bb.ymax - vert_height) < TOL, \
            f"Y max: expected {vert_height}, got {bb.ymax:.4f}"
    
        # The L-shape should NOT fill the full bounding box (it's missing the top-right corner)
        # A full box would have volume = 20 * 20 * 8 = 3200
        # The L-shape volume should be less than the full bounding box volume
        full_box_vol = horiz_width * vert_height * extrude_depth
        assert actual_vol < full_box_vol, \
            f"L-shape volume {actual_vol:.2f} should be less than full box {full_box_vol:.2f}"
    
        # The missing corner volume = (horiz_width - thickness) * (vert_height - thickness) * extrude_depth
        missing_corner_vol = (horiz_width - thickness) * (vert_height - thickness) * extrude_depth
        assert abs(actual_vol - (full_box_vol - missing_corner_vol)) / expected_vol < 0.01, \
            f"Volume with missing corner: expected {full_box_vol - missing_corner_vol:.2f}, got {actual_vol:.2f}"
    
        # Verify the interior corner point is NOT inside the solid
        # The point (15, 15, 4) is in the missing corner region
        interior_corner_point = (15.0, 15.0, 4.0)
        solid_shape = result.val()
        assert not solid_shape.isInside(interior_corner_point), \
            f"Point {interior_corner_point} should be OUTSIDE the L-bracket (missing corner), but is inside"
    
        # Verify a point in the horizontal leg IS inside the solid
        horiz_leg_point = (15.0, 4.0, 4.0)
        assert solid_shape.isInside(horiz_leg_point), \
            f"Point {horiz_leg_point} should be INSIDE the horizontal leg, but is outside"
    
        # Verify a point in the vertical leg IS inside the solid
        vert_leg_point = (4.0, 15.0, 4.0)
        assert solid_shape.isInside(vert_leg_point), \
            f"Point {vert_leg_point} should be INSIDE the vertical leg, but is outside"
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00996329/gpt_generated.stl')
