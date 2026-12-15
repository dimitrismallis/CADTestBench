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
        diameter = 0.955953
        radius = diameter / 2.0          # 0.477977
        width = 0.295686
        base_length = 0.163062
        top_length = 0.163062            # same as base → rectangle (degenerate trapezoid)
        trap_height = diameter - 0.698688  # 0.955953 - 0.698688 = 0.257265
    
        print(f"[Params] diameter={diameter:.6f}, radius={radius:.6f}")
        print(f"[Params] width={width:.6f}, base_length={base_length:.6f}")
        print(f"[Params] trap_height={trap_height:.6f}")
    
        # The shape is a circle with a rectangular notch cut from the top center.
        # The notch: width=base_length=0.163062, depth=trap_height=0.257265
        # Notch bottom at y = radius - trap_height = 0.477977 - 0.257265 = 0.220712
        # Notch top at y = radius (top of circle)
        # The notch is a slot - it does NOT remove the entire top cap.
        # The circle arcs on either side of the notch still reach up to:
        #   y_arc_at_notch_edge = sqrt(r^2 - (base_length/2)^2)
        half_base = base_length / 2.0
        y_arc_at_edge = math.sqrt(radius**2 - half_base**2)
        # So actual ymax of the shape = y_arc_at_edge
        # ymin = -radius
        # ylen = y_arc_at_edge + radius
        expected_ymax = y_arc_at_edge
        expected_ymin = -radius
        expected_ylen = y_arc_at_edge + radius
    
        print(f"[Params] half_base={half_base:.6f}")
        print(f"[Params] y_arc_at_edge={y_arc_at_edge:.6f}")
        print(f"[Params] expected_ymax={expected_ymax:.6f}, expected_ymin={expected_ymin:.6f}")
        print(f"[Params] expected_ylen={expected_ylen:.6f}")
    
        # --- Step 1: Create full cylinder ---
        cylinder = cq.Workplane("XY").circle(radius).extrude(width)
    
        # --- Debug: Step 1 ---
        bb1 = cylinder.val().BoundingBox()
        print(f"[Step 1 - Cylinder] BBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Cylinder] Expected: x={diameter:.6f}, y={diameter:.6f}, z={width:.6f}")
        vol1 = cylinder.val().Volume()
        expected_cyl_vol = math.pi * radius**2 * width
        print(f"[Step 1 - Cylinder] Volume={vol1:.6f}, expected={expected_cyl_vol:.6f}")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(vol1 - expected_cyl_vol)/expected_cyl_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Cut rectangular notch from top ---
        # Notch: x in [-base_length/2, +base_length/2]
        #        y from (radius - trap_height) up to beyond radius
        #        z full width [0, width]
        cut_y_bottom = radius - trap_height   # 0.220712
        cut_y_top = 2.0 * radius              # well above circle top
        cut_box_height = cut_y_top - cut_y_bottom
        cut_box_center_y = (cut_y_bottom + cut_y_top) / 2.0
        cut_box_center_z = width / 2.0
    
        print(f"[Step 2] cut_y_bottom={cut_y_bottom:.6f}, cut_y_top={cut_y_top:.6f}")
        print(f"[Step 2] cut_box_height={cut_box_height:.6f}, cut_box_center_y={cut_box_center_y:.6f}")
    
        # Create the cutting box
        cut_box = (
            cq.Workplane("XY")
            .box(base_length, cut_box_height, width, centered=True)
            .translate((0, cut_box_center_y, cut_box_center_z))
        )
    
        bb_cut = cut_box.val().BoundingBox()
        print(f"[Step 2 - CutBox] BBox: x=[{bb_cut.xmin:.4f},{bb_cut.xmax:.4f}], y=[{bb_cut.ymin:.4f},{bb_cut.ymax:.4f}], z=[{bb_cut.zmin:.4f},{bb_cut.zmax:.4f}]")
        print(f"[Step 2 - CutBox] Expected y: [{cut_y_bottom:.4f}, {cut_y_top:.4f}]")
        print(f"[Step 2 - CutBox] ymin {'PASS' if abs(bb_cut.ymin - cut_y_bottom) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - CutBox] ymax {'PASS' if abs(bb_cut.ymax - cut_y_top) < 0.001 else 'MISMATCH'}")
    
        # Perform the cut
        result = cylinder.cut(cut_box)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - After cut] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - After cut] Expected ylen~{expected_ylen:.6f}")
        vol2 = result.val().Volume()
        print(f"[Step 2 - After cut] Volume={vol2:.6f}")
        face_count2 = result.faces().size()
        print(f"[Step 2 - After cut] Face count={face_count2}")
        print(f"[Step 2 - After cut] xlen {'PASS' if abs(bb2.xlen - diameter) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - After cut] ylen {'PASS' if abs(bb2.ylen - expected_ylen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - After cut] zlen {'PASS' if abs(bb2.zlen - width) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Translate by (0, width/2, -0.272116) ---
        tx, ty, tz = 0.0, width / 2.0, -0.272116
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Translate] BBox: x=[{bb3.xmin:.4f},{bb3.xmax:.4f}], y=[{bb3.ymin:.4f},{bb3.ymax:.4f}], z=[{bb3.zmin:.4f},{bb3.zmax:.4f}]")
        print(f"[Step 3 - Translate] xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f}")
        expected_zmin = tz
        expected_zmax = tz + width
        # After translation by ty=width/2:
        expected_ymin_t = expected_ymin + ty
        expected_ymax_t = expected_ymax + ty
        print(f"[Step 3 - Translate] Expected z: [{expected_zmin:.6f}, {expected_zmax:.6f}]")
        print(f"[Step 3 - Translate] Expected y: [{expected_ymin_t:.6f}, {expected_ymax_t:.6f}]")
        vol3 = result.val().Volume()
        print(f"[Step 3 - Translate] Volume={vol3:.6f} (should equal {vol2:.6f})")
        print(f"[Step 3 - Translate] zmin {'PASS' if abs(bb3.zmin - expected_zmin) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] zmax {'PASS' if abs(bb3.zmax - expected_zmax) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] ymin {'PASS' if abs(bb3.ymin - expected_ymin_t) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Translate] ymax {'PASS' if abs(bb3.ymax - expected_ymax_t) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # X extent: full diameter (notch is narrow, circle extends to ±radius in x)
        assert abs(bb_final.xlen - diameter) < TOL, \
            f"X extent: expected ~{diameter:.6f}, got {bb_final.xlen:.6f}"
    
        # Y extent: circle with notch - ymax is arc height at notch edge x=±half_base
        assert abs(bb_final.ylen - expected_ylen) < TOL, \
            f"Y extent: expected ~{expected_ylen:.6f}, got {bb_final.ylen:.6f}"
    
        # Z extent: width
        assert abs(bb_final.zlen - width) < TOL, \
            f"Z extent: expected ~{width:.6f}, got {bb_final.zlen:.6f}"
    
        # Z position after translation
        assert abs(bb_final.zmin - tz) < TOL, \
            f"Z min: expected ~{tz:.6f}, got {bb_final.zmin:.6f}"
        assert abs(bb_final.zmax - (tz + width)) < TOL, \
            f"Z max: expected ~{tz + width:.6f}, got {bb_final.zmax:.6f}"
    
        # Y bounds after translation
        assert abs(bb_final.ymin - expected_ymin_t) < TOL, \
            f"Y min: expected ~{expected_ymin_t:.6f}, got {bb_final.ymin:.6f}"
        assert abs(bb_final.ymax - expected_ymax_t) < TOL, \
            f"Y max: expected ~{expected_ymax_t:.6f}, got {bb_final.ymax:.6f}"
    
        # Volume: positive and less than full cylinder
        actual_vol = result.val().Volume()
        full_cyl_vol = math.pi * radius**2 * width
        assert actual_vol > 0, f"Volume must be positive, got {actual_vol}"
        assert actual_vol < full_cyl_vol, \
            f"Volume {actual_vol:.6f} should be less than full cylinder {full_cyl_vol:.6f}"
    
        # The notch volume removed: approximate as the intersection of the rectangle with the cylinder
        # Rectangle cross-section: base_length x trap_height, centered at x=0, y from (r-trap_height) to r
        # This is bounded by the circle arc, so actual removed volume < base_length * trap_height * width
        max_removed_vol = base_length * trap_height * width
        assert actual_vol > full_cyl_vol - max_removed_vol, \
            f"Volume {actual_vol:.6f} should be > {full_cyl_vol - max_removed_vol:.6f} (full cyl minus max notch)"
    
        # Face count: at least 5
        # (2 flat ends + 1 cylindrical arc + 1 flat notch bottom + 2 flat notch sides)
        face_count_final = result.faces().size()
        print(f"[Final] Face count: {face_count_final}")
        assert face_count_final >= 5, \
            f"Face count: expected >= 5, got {face_count_final}"
    
        # Cylindrical face present
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces: {cyl_faces}")
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face, got {cyl_faces}"
    
        # Planar faces: 2 flat ends + notch faces = at least 3
        planar_faces = result.faces("%Plane").size()
        print(f"[Final] Planar faces: {planar_faces}")
        assert planar_faces >= 3, f"Expected at least 3 planar faces, got {planar_faces}"
    
        # Notch is present: check a point inside the notch is NOT inside the solid
        # Point at center of notch: x=0, y=radius-trap_height/2, z=width/2 → after translation: z=width/2+tz
        notch_check_x = 0.0
        notch_check_y = (radius - trap_height / 2.0) + ty   # inside notch y range, after translation
        notch_check_z = width / 2.0 + tz
        solid_shape = result.val()
        point_in_notch = (notch_check_x, notch_check_y, notch_check_z)
        # The notch center y (before translation) = radius - trap_height/2 = 0.477977 - 0.128633 = 0.349344
        # This is inside the circle (dist from origin = 0.349344 < radius=0.477977)
        # But it's inside the notch rectangle (x=0 < half_base, y > radius-trap_height)
        # So this point should NOT be inside the solid
        is_inside = solid_shape.isInside(cq.Vector(*point_in_notch))
        print(f"[Final] Point in notch {point_in_notch} isInside={is_inside} (expected False)")
        assert not is_inside, \
            f"Point {point_in_notch} should be outside solid (in notch), but isInside={is_inside}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681831/gpt_generated.stl')
