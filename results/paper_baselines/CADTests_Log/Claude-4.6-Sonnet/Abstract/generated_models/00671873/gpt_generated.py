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
        # Base rectangle (bottom step): width x height
        base_w = 80.0   # width in X
        base_h = 20.0   # height in Z
        # Top rectangle (second step): width x height
        top_w  = 50.0   # width in X (centered on base)
        top_h  = 20.0   # height in Z
        # Extrusion depth (Y direction)
        depth  = 60.0
    
        # The profile is drawn in the XZ plane (using XZ workplane)
        # Profile shape (viewed from the side):
        #
        #   |<-- top_w=50 -->|
        #   +----------------+   <- z = base_h + top_h = 40
        #   |                |
        #   |   top step     |   height = top_h = 20
        #   |                |
        #   +----+      +----+   <- z = base_h = 20
        #        |      |
        #   +----+------+----+   <- z = 0
        #   |                |
        #   |   base step    |   height = base_h = 20
        #   |                |
        #   +----------------+   <- z = 0
        #   |<--- base_w=80 -->|
        #
        # The top step is centered on the base.
        # Coordinates (X, Z):
        #   Start at bottom-left of base: (-base_w/2, 0)
        #   Go clockwise around the profile.
    
        bx = base_w / 2   # 40
        tx = top_w  / 2   # 25
    
        # Profile vertices (X, Z) going counter-clockwise (for correct normal):
        # Bottom-left -> bottom-right -> step-right-bottom -> step-right-top ->
        # top-right -> top-left -> step-left-top -> step-left-bottom -> back to start
        profile_pts = [
            (-bx,  0),           # 0: bottom-left of base
            ( bx,  0),           # 1: bottom-right of base
            ( bx,  base_h),      # 2: right side, top of base / bottom of step notch
            ( tx,  base_h),      # 3: right inner corner (step)
            ( tx,  base_h + top_h),  # 4: top-right of top step
            (-tx,  base_h + top_h),  # 5: top-left of top step
            (-tx,  base_h),      # 6: left inner corner (step)
            (-bx,  base_h),      # 7: left side, top of base / bottom of step notch
        ]
    
        # --- Step 1: Build the 2D profile as a closed wire in the XZ plane ---
        # We use the XZ workplane so X stays X and Z becomes the "up" direction
        # In XZ workplane: horizontal = X, vertical = Z (mapped to Y in sketch coords)
        # We'll draw in XY of the workplane (which maps to XZ in 3D)
    
        profile = (
            cq.Workplane("XZ")
            .moveTo(profile_pts[0][0], profile_pts[0][1])
            .lineTo(profile_pts[1][0], profile_pts[1][1])
            .lineTo(profile_pts[2][0], profile_pts[2][1])
            .lineTo(profile_pts[3][0], profile_pts[3][1])
            .lineTo(profile_pts[4][0], profile_pts[4][1])
            .lineTo(profile_pts[5][0], profile_pts[5][1])
            .lineTo(profile_pts[6][0], profile_pts[6][1])
            .lineTo(profile_pts[7][0], profile_pts[7][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        bb1 = wire.BoundingBox()
        print(f"[Step 1 - Profile Wire] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Profile Wire] Expected: xlen={base_w:.1f}, ylen~0, zlen={base_h+top_h:.1f}")
        print(f"[Step 1 - Profile Wire] xlen PASS={abs(bb1.xlen - base_w) < 0.1}, zlen PASS={abs(bb1.zlen - (base_h+top_h)) < 0.1}")
        edge_count = profile.edges().size()
        print(f"[Step 1 - Profile Wire] Edge count: {edge_count} (expected 8)")
        print(f"[Step 1 - Profile Wire] {'PASS' if edge_count == 8 else 'MISMATCH: edge count wrong'}")
    
        # --- Step 2: Extrude the profile along Y axis ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen={base_w:.1f}, ylen={depth:.1f}, zlen={base_h+top_h:.1f}")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb2.xlen - base_w) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb2.ylen - depth) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb2.zlen - (base_h+top_h)) < 0.1 else 'MISMATCH'}")
    
        # Volume: profile area * depth
        # Profile area = base rectangle + top rectangle
        base_area = base_w * base_h
        top_area  = top_w  * top_h
        profile_area = base_area + top_area
        expected_vol = profile_area * depth
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # The L-shaped profile extruded gives:
        # 2 end faces (front/back) + perimeter faces
        # Perimeter has 8 edges -> 8 side faces + 2 end faces = 10 total
        print(f"[Step 2 - Extrude] Expected ~10 faces (8 sides + 2 ends)")
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 10 else 'MISMATCH: face count'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - base_w) < TOL, \
            f"X extent: expected {base_w}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - depth) < TOL, \
            f"Y extent (depth): expected {depth}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - (base_h + top_h)) < TOL, \
            f"Z extent (total height): expected {base_h+top_h}, got {bb.zlen:.4f}"
    
        # Symmetry: centered on X=0
        assert abs(bb.xmin + bb.xmax) < TOL, \
            f"X symmetry: xmin+xmax should be ~0, got {bb.xmin+bb.xmax:.4f}"
    
        # Bottom at Z=0
        assert abs(bb.zmin) < TOL, \
            f"Z bottom: expected 0, got {bb.zmin:.4f}"
    
        # Volume check
        expected_vol = (base_w * base_h + top_w * top_h) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 10 faces for an L-shaped extrusion
        fc = result.faces().size()
        assert fc == 10, f"Face count: expected 10, got {fc}"
    
        # Two planar end faces (front and back, perpendicular to Y)
        y_faces = result.faces("|Y").size()
        assert y_faces == 2, f"Y-parallel faces (end caps): expected 2, got {y_faces}"
    
        # Check that the top step is narrower than the base
        # The top face (at max Z) should have width = top_w
        top_face_bb = result.faces(">Z").val().BoundingBox()
        assert abs(top_face_bb.xlen - top_w) < TOL, \
            f"Top face width: expected {top_w}, got {top_face_bb.xlen:.4f}"
    
        # Check that the bottom face (at min Z) has width = base_w
        bot_face_bb = result.faces("<Z").val().BoundingBox()
        assert abs(bot_face_bb.xlen - base_w) < TOL, \
            f"Bottom face width: expected {base_w}, got {bot_face_bb.xlen:.4f}"
    
        # The step faces (horizontal ledges) should be at Z = base_h
        # These are faces with normal in +Z or -Z direction at intermediate Z
        # Check there are planar faces at z = base_h (the step ledges)
        solid = result.val()
        step_z = base_h
        # A point on the left ledge (between base and top step)
        left_ledge_pt  = cq.Vector(-(bx + tx)/2, 0, step_z)
        right_ledge_pt = cq.Vector( (bx + tx)/2, 0, step_z)
        # These points should be on the surface (inside or on boundary)
        # Check that the solid contains points just below the ledge
        pt_below_left  = (-(bx + tx)/2, 0, step_z - 1)
        pt_above_left  = (-(bx + tx)/2, 0, step_z + 1)
        assert solid.isInside(pt_below_left), \
            f"Point below left ledge should be inside solid: {pt_below_left}"
        assert not solid.isInside(pt_above_left), \
            f"Point above left ledge (outside top step) should NOT be inside solid: {pt_above_left}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00671873/gpt_generated.stl')
