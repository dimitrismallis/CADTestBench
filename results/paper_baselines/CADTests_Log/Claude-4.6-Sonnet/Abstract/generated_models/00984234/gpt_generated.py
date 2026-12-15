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
        rect_w = 60.0    # full rectangle width
        rect_h = 40.0    # full rectangle height
        cut_w  = 10.0    # corner cutout width
        cut_h  = 10.0    # corner cutout height
        extrude_depth = 5.0  # extrusion depth
    
        # The rectangle spans from (-30, -20) to (30, 20) when centered.
        # Bottom-left corner cutout: from (-30, -20) to (-30+cut_w, -20+cut_h)
        # Bottom-right corner cutout: from (30-cut_w, -20) to (30, -20+cut_h)
        #
        # Profile traced counter-clockwise starting from bottom-left inner corner:
        # (-30+cut_w, -20)  -> (30-cut_w, -20)   [bottom edge between cutouts]
        # (30-cut_w, -20)   -> (30-cut_w, -20+cut_h) [right cutout inner vertical]
        # (30-cut_w, -20+cut_h) -> (30, -20+cut_h)   [right cutout inner horizontal]
        # (30, -20+cut_h)   -> (30, 20)           [right side up]
        # (30, 20)          -> (-30, 20)          [top edge]
        # (-30, 20)         -> (-30, -20+cut_h)   [left side down]
        # (-30, -20+cut_h)  -> (-30+cut_w, -20+cut_h) [left cutout inner horizontal]
        # (-30+cut_w, -20+cut_h) -> (-30+cut_w, -20)  [left cutout inner vertical]
        # close back to start
    
        x0 = -rect_w / 2   # -30
        x1 =  rect_w / 2   #  30
        y0 = -rect_h / 2   # -20
        y1 =  rect_h / 2   #  20
    
        # --- Step 1: Draw the 2D profile with corner cutouts ---
        profile = (
            cq.Workplane("XY")
            .moveTo(x0 + cut_w, y0)
            .lineTo(x1 - cut_w, y0)
            .lineTo(x1 - cut_w, y0 + cut_h)
            .lineTo(x1,         y0 + cut_h)
            .lineTo(x1,         y1)
            .lineTo(x0,         y1)
            .lineTo(x0,         y0 + cut_h)
            .lineTo(x0 + cut_w, y0 + cut_h)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        print(f"[Step 1 - Profile wire] Type: {type(wire)}")
        bb = wire.BoundingBox()
        print(f"[Step 1 - Profile wire] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}")
        print(f"[Step 1 - Profile wire] Expected: x={rect_w:.2f}, y={rect_h:.2f}")
        print(f"[Step 1 - Profile wire] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}, ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 1 - Profile wire] {'PASS' if abs(bb.xlen - rect_w) < 0.01 and abs(bb.ylen - rect_h) < 0.01 else 'MISMATCH: bounding box wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={rect_w:.2f}, y={rect_h:.2f}, z={extrude_depth:.2f}")
    
        vol = result.val().Volume()
        # Volume = full rect area - 2 corner cutouts * extrude_depth
        full_area = rect_w * rect_h
        cutout_area = 2 * cut_w * cut_h
        expected_vol = (full_area - cutout_area) * extrude_depth
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # Profile has 8 edges -> 8 side faces + 1 top + 1 bottom = 10 faces
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 10 else f'MISMATCH: expected 10 faces, got {face_count}'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - rect_w) < TOL, f"X extent: expected {rect_w}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - rect_h) < TOL, f"Y extent: expected {rect_h}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - extrude_depth) < TOL, f"Z extent: expected {extrude_depth}, got {bb_f.zlen}"
    
        # Volume
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.1, f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 8 side faces + 1 top + 1 bottom = 10
        assert result.faces().size() == 10, f"Face count: expected 10, got {result.faces().size()}"
    
        # Top and bottom planar faces
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Top face Z position
        top_z = result.faces(">Z").val().BoundingBox().zmax
        assert abs(top_z - extrude_depth) < TOL, f"Top face Z: expected {extrude_depth}, got {top_z}"
    
        # Bottom face Z position
        bot_z = result.faces("<Z").val().BoundingBox().zmin
        assert abs(bot_z - 0.0) < TOL, f"Bottom face Z: expected 0.0, got {bot_z}"
    
        # Verify the two corner cutouts exist by checking points inside cutout regions are NOT inside the solid
        solid = result.val()
        # Bottom-left cutout center: (-30 + cut_w/2, -20 + cut_h/2, extrude_depth/2)
        bl_cutout_center = (x0 + cut_w/2, y0 + cut_h/2, extrude_depth/2)
        assert not solid.isInside(bl_cutout_center), f"Bottom-left cutout region should be empty, but point {bl_cutout_center} is inside solid"
    
        # Bottom-right cutout center: (30 - cut_w/2, -20 + cut_h/2, extrude_depth/2)
        br_cutout_center = (x1 - cut_w/2, y0 + cut_h/2, extrude_depth/2)
        assert not solid.isInside(br_cutout_center), f"Bottom-right cutout region should be empty, but point {br_cutout_center} is inside solid"
    
        # Verify a point in the main body IS inside the solid
        center_point = (0.0, 0.0, extrude_depth/2)
        assert solid.isInside(center_point), f"Center point {center_point} should be inside solid"
    
        print("[Final verification] All assertions passed!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00984234/gpt_generated.stl')
