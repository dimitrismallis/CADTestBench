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
        col_width    = 0.416667   # width of each upright column
        horiz_thick  = 0.083333   # thickness of horizontal section
        total_width  = 1.0        # total width of U shape
        col_height   = col_width  # 0.416667
        total_height = col_height + horiz_thick  # 0.5
        extrude_depth = 0.475     # extrusion depth (Z direction)
        hole_dia     = 0.1375     # hole diameter
        hole_radius  = hole_dia / 2.0
        inner_gap    = total_width - 2 * col_width  # ~0.166666
    
        print(f"[Params] col_width={col_width}, horiz_thick={horiz_thick}")
        print(f"[Params] total_width={total_width}, col_height={col_height}, total_height={total_height}")
        print(f"[Params] inner_gap={inner_gap:.6f}, extrude_depth={extrude_depth}")
        print(f"[Params] hole_dia={hole_dia}, hole_radius={hole_radius}")
    
        half_w        = total_width / 2.0
        x_left_outer  = -half_w
        x_left_inner  = -half_w + col_width
        x_right_inner =  half_w - col_width
        x_right_outer =  half_w
    
        # --- Step 1: Create U-shaped sketch in XY plane ---
        # Horizontal bar: y=0 to y=horiz_thick, full width
        # Left column:  x=x_left_outer  to x=x_left_inner,  y=horiz_thick to y=total_height
        # Right column: x=x_right_inner to x=x_right_outer, y=horiz_thick to y=total_height
        u_shape = (
            cq.Workplane("XY")
            .moveTo(x_left_outer, 0)
            .lineTo(x_right_outer, 0)
            .lineTo(x_right_outer, total_height)
            .lineTo(x_right_inner, total_height)
            .lineTo(x_right_inner, horiz_thick)
            .lineTo(x_left_inner,  horiz_thick)
            .lineTo(x_left_inner,  total_height)
            .lineTo(x_left_outer,  total_height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_bb = u_shape.val().BoundingBox()
        print(f"[Step 1 - U-sketch] BoundingBox: x={wire_bb.xlen:.4f}, y={wire_bb.ylen:.4f}")
        print(f"[Step 1 - U-sketch] Expected: x={total_width:.4f}, y={total_height:.4f}")
        x_ok = abs(wire_bb.xlen - total_width) < 0.001
        y_ok = abs(wire_bb.ylen - total_height) < 0.001
        print(f"[Step 1 - U-sketch] {'PASS' if x_ok and y_ok else 'MISMATCH: sketch dimensions wrong'}")
    
        # --- Step 2: Extrude U-shape along +Z ---
        result = u_shape.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb  = result.val().BoundingBox()
        vol = result.val().Volume()
        u_area       = total_width * total_height - inner_gap * col_height
        expected_vol = u_area * extrude_depth
        face_count   = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 10)")
        vol_ok = abs(vol - expected_vol) < 0.001
        bb_ok  = (abs(bb.xlen - total_width) < 0.001 and
                  abs(bb.ylen - total_height) < 0.001 and
                  abs(bb.zlen - extrude_depth) < 0.001)
        print(f"[Step 2 - Extrude] {'PASS' if vol_ok and bb_ok and face_count == 10 else 'MISMATCH'}")
    
        # Print all face centers for diagnosis
        print("[Step 2] All face centers:")
        for i, f in enumerate(result.faces().vals()):
            c = f.Center()
            n = f.normalAt()
            print(f"  Face {i}: center=({c.x:.4f},{c.y:.4f},{c.z:.4f}), "
                  f"normal=({n.x:.3f},{n.y:.3f},{n.z:.3f}), area={f.Area():.6f}")
    
        # --- Step 3: Create cutting cylinder for the hole ---
        # The hole is at the center of the horizontal surface.
        # Horizontal bar spans: x in [-0.5, 0.5], y in [0, horiz_thick], z in [0, extrude_depth]
        # Hole center in world coords: (0, ?, extrude_depth/2)
        # The hole goes through the Y-thickness of the horizontal bar (y=0 to y=horiz_thick).
        #
        # Build cutter on XZ plane (normal = +Y), origin at world (0, 0, 0).
        # In XZ plane: local_x = world_x, local_y = world_z.
        # Place circle at local (0, extrude_depth/2) → world (0, 0, extrude_depth/2).
        # Extrude in +Y by horiz_thick → cylinder from y=0 to y=horiz_thick.
    
        cutter = (
            cq.Workplane("XZ", origin=(0, 0, 0))
            .center(0, extrude_depth / 2.0)   # move to z=extrude_depth/2 in world
            .circle(hole_radius)
            .extrude(horiz_thick)              # extrude in +Y
        )
    
        # --- Debug: Step 3a - Cutter ---
        cbb = cutter.val().BoundingBox()
        print(f"[Step 3 - Cutter] BoundingBox: x={cbb.xlen:.4f}, y={cbb.ylen:.4f}, z={cbb.zlen:.4f}")
        print(f"[Step 3 - Cutter] xmin={cbb.xmin:.4f}, xmax={cbb.xmax:.4f}")
        print(f"[Step 3 - Cutter] ymin={cbb.ymin:.4f}, ymax={cbb.ymax:.4f}")
        print(f"[Step 3 - Cutter] zmin={cbb.zmin:.4f}, zmax={cbb.zmax:.4f}")
        print(f"[Step 3 - Cutter] Expected: x~[-{hole_radius:.4f},{hole_radius:.4f}], "
              f"y=[0,{horiz_thick:.4f}], z~[{extrude_depth/2-hole_radius:.4f},{extrude_depth/2+hole_radius:.4f}]")
        y_from_zero = abs(cbb.ymin) < 0.001
        y_to_thick  = abs(cbb.ymax - horiz_thick) < 0.001
        print(f"[Step 3 - Cutter] y range {'PASS' if y_from_zero and y_to_thick else 'MISMATCH'}")
    
        # --- Step 3b: Boolean cut ---
        result = result.cut(cutter)
    
        # --- Debug: Step 3b - After cut ---
        bb           = result.val().BoundingBox()
        vol_with_hole = result.val().Volume()
        hole_vol      = math.pi * hole_radius**2 * horiz_thick
        expected_vol_hole = expected_vol - hole_vol
        cyl_faces     = result.faces("%Cylinder").size()
        vol_removed   = expected_vol - vol_with_hole
        print(f"[Step 3 - Hole] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 3 - Hole] Volume: {vol_with_hole:.6f}, Expected: {expected_vol_hole:.6f}")
        print(f"[Step 3 - Hole] Hole vol removed: {vol_removed:.6f}, Expected: {hole_vol:.6f}")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        vol_ok2 = abs(vol_with_hole - expected_vol_hole) < 0.001
        print(f"[Step 3 - Hole] {'PASS' if cyl_faces >= 1 and vol_ok2 else 'MISMATCH'}")
    
        # Print all face centers after hole
        print("[Step 3] All face centers after hole:")
        for i, f in enumerate(result.faces().vals()):
            c = f.Center()
            print(f"  Face {i}: center=({c.x:.4f},{c.y:.4f},{c.z:.4f}), area={f.Area():.6f}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb  = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - total_width) < TOL, \
            f"X extent: expected {total_width}, got {bb.xlen}"
        assert abs(bb.ylen - total_height) < TOL, \
            f"Y extent: expected {total_height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth}, got {bb.zlen}"
    
        # Volume
        u_area_final      = total_width * total_height - inner_gap * col_height
        solid_vol         = u_area_final * extrude_depth
        hole_vol_final    = math.pi * hole_radius**2 * horiz_thick
        expected_final_vol = solid_vol - hole_vol_final
        actual_vol        = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < 0.02, \
            f"Volume: expected ~{expected_final_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical face (hole wall)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 1, \
            f"Expected at least 1 cylindrical face (hole), got {cyl_count}"
    
        # Hole center must be outside solid
        # Hole center in world: (0, horiz_thick/2, extrude_depth/2)
        solid_shape = result.val()
        hole_center = (0.0, horiz_thick / 2.0, extrude_depth / 2.0)
        hole_center_inside = solid_shape.isInside(hole_center)
        print(f"[Final] Hole center {hole_center} inside solid: {hole_center_inside} (expected: False)")
        assert not hole_center_inside, \
            f"Hole center {hole_center} should be outside (hollow) the solid"
    
        # Column regions must be solid
        left_col_pt  = (-half_w + col_width/2, horiz_thick + col_height/2, extrude_depth/2)
        right_col_pt = ( half_w - col_width/2, horiz_thick + col_height/2, extrude_depth/2)
        assert solid_shape.isInside(left_col_pt), \
            f"Left column center {left_col_pt} should be inside the solid"
        assert solid_shape.isInside(right_col_pt), \
            f"Right column center {right_col_pt} should be inside the solid"
        print(f"[Final] Left column inside: True, Right column inside: True")
    
        # Inner gap must be hollow
        inner_gap_pt = (0.0, horiz_thick + col_height/2, extrude_depth/2)
        assert not solid_shape.isInside(inner_gap_pt), \
            f"Inner gap {inner_gap_pt} of U should be hollow"
        print(f"[Final] Inner gap hollow: True")
    
        # Horizontal bar away from hole must be solid
        horiz_bar_pt = (half_w - col_width/2, horiz_thick/2, extrude_depth/2)
        assert solid_shape.isInside(horiz_bar_pt), \
            f"Horizontal bar point {horiz_bar_pt} should be inside the solid"
        print(f"[Final] Horizontal bar solid: True")
    
        # Line through hole in Y direction must intersect exactly 2 faces
        hole_faces = solid_shape.facesIntersectedByLine(
            (0.0, -1.0, extrude_depth / 2.0),
            (0.0,  1.0, 0.0)
        )
        print(f"[Final] Faces intersected by Y-line through hole: {len(hole_faces)} "
              f"(expected 2: bottom + inner top)")
        assert len(hole_faces) == 2, \
            f"Expected 2 faces intersected by Y-line through hole, got {len(hole_faces)}"
    
        print("[Final] All assertions PASSED!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00996001/gpt_generated.stl')
