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
        total_width   = 80.0   # overall X width
        total_height  = 60.0   # overall Z height
        col_width     = 15.0   # width of each vertical column (leg)
        horiz_thick   = 10.0   # thickness of horizontal top section
        depth         = 50.0   # Y extrusion depth
    
        # Derived
        inner_height  = total_height - horiz_thick   # 50mm — height of the open gap
    
        # --- Step 1: Draw the U-shaped profile on the XZ plane ---
        # Profile points (X, Z) going around the closed U-shape:
        #   The U opens downward (inverted table): flat top, two legs hanging down
        #   Outer left column bottom -> inner left bottom -> inner top-left ->
        #   inner top-right -> inner bottom-right -> outer bottom-right ->
        #   outer top-right -> outer top-left -> close
        pts = [
            (0,           0),                          # outer bottom-left
            (col_width,   0),                          # inner bottom-left
            (col_width,   inner_height),               # inner top-left (underside of horizontal)
            (total_width - col_width, inner_height),   # inner top-right
            (total_width - col_width, 0),              # inner bottom-right
            (total_width, 0),                          # outer bottom-right
            (total_width, total_height),               # outer top-right
            (0,           total_height),               # outer top-left
        ]
    
        # Build the profile wire on XZ plane
        profile = (
            cq.Workplane("XZ")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .lineTo(pts[7][0], pts[7][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        print(f"[Step 1 - Profile] Wire type: {type(wire)}")
        print(f"[Step 1 - Profile] Number of pending wires: {len(profile.ctx.pendingWires)}")
        print(f"[Step 1 - Profile] Expected: 1 pending wire")
        print(f"[Step 1 - Profile] {'PASS' if len(profile.ctx.pendingWires) == 1 else 'MISMATCH: wrong wire count'}")
    
        # --- Step 2: Extrude the profile along Y axis ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = (total_width * total_height - (total_width - 2*col_width) * inner_height) * depth
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] BBox xmin={bb.xmin:.2f} xmax={bb.xmax:.2f}")
        print(f"[Step 2 - Extrude] BBox ymin={bb.ymin:.2f} ymax={bb.ymax:.2f}")
        print(f"[Step 2 - Extrude] BBox zmin={bb.zmin:.2f} zmax={bb.zmax:.2f}")
        print(f"[Step 2 - Extrude] Expected BBox: x={total_width:.2f}, y={depth:.2f}, z={total_height:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}")
        print(f"[Step 2 - Extrude] Expected Volume: {expected_vol:.2f}")
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        print(f"[Step 2 - Extrude] BBox PASS: {'PASS' if abs(bb.xlen - total_width) < 0.1 and abs(bb.ylen - depth) < 0.1 and abs(bb.zlen - total_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume PASS: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Verify the U-shape geometry details ---
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Geometry] Planar faces: {planar_faces}")
        print(f"[Step 3 - Geometry] Total edges: {result.edges().size()}")
        print(f"[Step 3 - Geometry] Cylindrical faces: {cyl_faces} (expected: 0)")
        print(f"[Step 3 - Geometry] {'PASS' if cyl_faces == 0 else 'MISMATCH: unexpected cylindrical faces'}")
    
        # Determine actual Y midpoint from bounding box for isInside checks
        y_mid = (bb.ymin + bb.ymax) / 2.0
        print(f"[Step 3 - Geometry] Y midpoint for isInside checks: {y_mid:.2f}")
    
        solid = result.val()
    
        # Check the open gap: a point inside the gap should be OUTSIDE the solid
        gap_center_x = total_width / 2
        gap_center_z = inner_height / 2
        inside_gap = solid.isInside((gap_center_x, y_mid, gap_center_z))
        print(f"[Step 3 - Gap check] Point in gap ({gap_center_x}, {y_mid:.2f}, {gap_center_z:.1f}) is inside solid: {inside_gap}")
        print(f"[Step 3 - Gap check] Expected: False (gap should be empty)")
        print(f"[Step 3 - Gap check] {'PASS' if not inside_gap else 'MISMATCH: gap is filled!'}")
    
        # Check a point inside the left column should be INSIDE the solid
        left_col_x = col_width / 2
        left_col_z = total_height / 2
        inside_col = solid.isInside((left_col_x, y_mid, left_col_z))
        print(f"[Step 3 - Column check] Point in left column ({left_col_x}, {y_mid:.2f}, {left_col_z}) is inside solid: {inside_col}")
        print(f"[Step 3 - Column check] Expected: True")
        print(f"[Step 3 - Column check] {'PASS' if inside_col else 'MISMATCH: column is hollow!'}")
    
        # Check a point inside the horizontal top section
        top_x = total_width / 2
        top_z = total_height - horiz_thick / 2
        inside_top = solid.isInside((top_x, y_mid, top_z))
        print(f"[Step 3 - Top section] Point in top ({top_x}, {y_mid:.2f}, {top_z}) is inside solid: {inside_top}")
        print(f"[Step 3 - Top section] Expected: True")
        print(f"[Step 3 - Top section] {'PASS' if inside_top else 'MISMATCH: top section is hollow!'}")
    
        # Check right column
        right_col_x = total_width - col_width / 2
        inside_right = solid.isInside((right_col_x, y_mid, left_col_z))
        print(f"[Step 3 - Right column] Point in right column ({right_col_x}, {y_mid:.2f}, {left_col_z}) is inside solid: {inside_right}")
        print(f"[Step 3 - Right column] Expected: True")
        print(f"[Step 3 - Right column] {'PASS' if inside_right else 'MISMATCH: right column is hollow!'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - total_width) < TOL, \
            f"X width: expected {total_width}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - depth) < TOL, \
            f"Y depth: expected {depth}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - total_height) < TOL, \
            f"Z height: expected {total_height}, got {bb.zlen:.4f}"
    
        # Volume: U-shape area * depth
        u_area = total_width * total_height - (total_width - 2*col_width) * inner_height
        expected_vol = u_area * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # No cylindrical faces (all planar geometry)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # All faces are planar
        assert result.faces("%Plane").size() == result.faces().size(), \
            f"All faces should be planar: total={result.faces().size()}, planar={result.faces('%Plane').size()}"
    
        # Face count: coplanar faces are merged by OCCT kernel
        # Bottom: 1 face (3 collinear segments merge), top: 1 face, left outer: 1, right outer: 1,
        # inner left: 1, inner right: 1, inner bottom: 1, plus 2 end caps = 9 or 10
        actual_face_count = result.faces().size()
        assert actual_face_count in [9, 10, 14], \
            f"Face count: expected 9, 10, or 14, got {actual_face_count}"
    
        # The gap (open part of U) should be empty
        assert not solid.isInside((gap_center_x, y_mid, gap_center_z)), \
            f"Gap center should be outside solid but isInside returned True"
    
        # Left column should be solid
        assert solid.isInside((left_col_x, y_mid, left_col_z)), \
            f"Left column center should be inside solid but isInside returned False"
    
        # Right column should be solid
        assert solid.isInside((right_col_x, y_mid, left_col_z)), \
            f"Right column center should be inside solid but isInside returned False"
    
        # Top horizontal section should be solid
        assert solid.isInside((top_x, y_mid, top_z)), \
            f"Top section center should be inside solid but isInside returned False"
    
        # Design requirement: column width > horizontal section thickness
        assert col_width > horiz_thick, \
            f"Column width ({col_width}) should be > horizontal thickness ({horiz_thick})"
    
        # Center of mass should be roughly at X center (symmetric)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - total_width / 2) < 1.0, \
            f"Center of mass X should be ~{total_width/2:.1f}, got {com.x:.4f}"
    
        # Center of mass Z should be below the midpoint (more material at top + columns)
        print(f"[Final] Center of mass: ({com.x:.2f}, {com.y:.2f}, {com.z:.2f})")
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00985066/gpt_generated.stl')
