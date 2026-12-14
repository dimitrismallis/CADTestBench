import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        """
        Create an extruded 'R' letter shape.
    
        The R is defined on a ~40 x 60 mm grid:
        - Stem: left vertical bar
        - Bowl: upper-right D-shaped loop
        - Leg: diagonal strut at lower right
        Extrusion depth: 10 mm
        """
    
        # --- Parameters ---
        extrude_depth = 10.0
    
        # R dimensions
        H = 60.0        # total height
        W = 40.0        # total width
        stem_w = 10.0   # stem width
        bowl_h = 30.0   # bowl height (top half)
        bowl_r_outer = 15.0  # outer bowl radius (half of bowl_h)
        bowl_r_inner = 9.0   # inner bowl radius
        inner_x = stem_w + 2.0  # inner bowl left edge x
    
        # --- Step 1: Build the outer R profile as a closed wire ---
        # We trace the outline of the R letter:
        # The R outline (outer boundary):
        #   Bottom-left corner -> up left side -> top-left -> top-right arc -> 
        #   down right of bowl -> junction -> leg diagonal -> bottom-right -> back
    
        # Key points for the outer R:
        # Stem outer left: x=0
        # Stem outer right: x=stem_w
        # Bowl outer right: x = stem_w + 2*bowl_r_outer = 10 + 30 = 40
        # Bowl center Y: y = H - bowl_r_outer = 60 - 15 = 45
        # Bowl top: y = H = 60
        # Bowl bottom: y = H - 2*bowl_r_outer = 30
    
        bowl_cx = stem_w  # bowl center x (left edge of bowl)
        bowl_cy = H - bowl_r_outer  # bowl center y = 45
    
        # Outer profile points:
        # P0: (0, 0) - bottom left
        # P1: (0, H) - top left
        # P2: (stem_w, H) - top, start of bowl top
        # Arc from P2 to P3 through top of bowl: center=(stem_w, bowl_cy), r=bowl_r_outer
        # P3: (stem_w, H - 2*bowl_r_outer) = (10, 30) - bowl bottom right on stem side
        # P4: (stem_w + bowl_r_outer, bowl_cy) = (25, 45) - rightmost point of bowl (arc midpoint)
        # P3: (stem_w, 30) - bottom of bowl on left
        # Then leg: from (stem_w, 30) we go to junction, then diagonal to bottom right
        # Leg goes from (stem_w + bowl_r_outer, bowl_cy - bowl_r_outer) area to (W, 0)
        # Actually the leg starts at the bowl bottom-right area
    
        # Let me redefine more carefully:
        # The outer bowl arc goes from (stem_w, H) clockwise around to (stem_w, H - 2*bowl_r_outer)
        # The midpoint of this arc (rightmost) is at (stem_w + bowl_r_outer, bowl_cy)
    
        # After the bowl, we have the leg:
        # From (stem_w, 30) -> diagonal to (W, 0) -> back to (0, 0)
    
        # Build outer wire
        outer_wire = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(0, H)           # left side of stem going up
            .lineTo(stem_w, H)      # top of stem going right
            # Arc: from (stem_w, H) around the bowl to (stem_w, H - 2*bowl_r_outer)
            # Arc center is at (stem_w, bowl_cy) = (10, 45)
            # Midpoint of arc (rightmost point): (stem_w + bowl_r_outer, bowl_cy) = (25, 45)
            .threePointArc(
                (stem_w + bowl_r_outer, bowl_cy),   # midpoint (25, 45)
                (stem_w, H - 2 * bowl_r_outer)       # end point (10, 30)
            )
            .lineTo(W, 0)           # diagonal leg to bottom right
            .close()                # back to (0, 0)
        )
    
        # --- Debug: Step 1 ---
        bb = outer_wire.val().BoundingBox()
        print(f"[Step 1 - Outer wire] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer wire] Expected: ~{W} x {H} x 0")
        print(f"[Step 1 - Outer wire] {'PASS' if abs(bb.xlen - W) < 1.0 and abs(bb.ylen - H) < 1.0 else 'MISMATCH: outer wire dimensions wrong'}")
    
        # --- Step 2: Build the inner bowl cutout wire ---
        # Inner bowl: same center, smaller radius
        # Inner arc from (stem_w, H - (bowl_r_outer - bowl_r_inner)) going around
        # Actually: inner bowl top = (stem_w, H - (bowl_r_outer - bowl_r_inner))
        # Let's define inner bowl:
        # It sits inside the outer bowl, offset by ~(bowl_r_outer - bowl_r_inner) from top
        # Inner top: (stem_w, H - (bowl_r_outer - bowl_r_inner)) = (10, 60 - 6) = (10, 54)
        # Inner bottom: (stem_w, H - (bowl_r_outer - bowl_r_inner) - 2*bowl_r_inner) = (10, 54 - 18) = (10, 36)
        # Inner midpoint: (stem_w + bowl_r_inner, bowl_cy) = (19, 45)
    
        inner_top_y = H - (bowl_r_outer - bowl_r_inner)      # 54
        inner_bot_y = inner_top_y - 2 * bowl_r_inner          # 36
        inner_mid_x = stem_w + bowl_r_inner                   # 19
    
        inner_wire = (
            cq.Workplane("XY")
            .moveTo(stem_w, inner_top_y)
            .threePointArc(
                (inner_mid_x, bowl_cy),          # midpoint (19, 45)
                (stem_w, inner_bot_y)             # end (10, 36)
            )
            .lineTo(stem_w, inner_top_y)         # close back up the left side
            .close()
        )
    
        # --- Debug: Step 2 ---
        bb2 = inner_wire.val().BoundingBox()
        print(f"[Step 2 - Inner wire] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Inner wire] Expected: ~{bowl_r_inner} x {2*bowl_r_inner} x 0")
        print(f"[Step 2 - Inner wire] {'PASS' if abs(bb2.xlen - bowl_r_inner) < 1.0 else 'MISMATCH: inner wire width wrong'}")
    
        # --- Step 3: Create the R face by combining outer and inner wires ---
        # Use the Sketch API to create the R face with a hole
    
        # Build the R as: extrude outer shape, then cut inner bowl
        # First extrude the outer shape
        outer_face = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(0, H)
            .lineTo(stem_w, H)
            .threePointArc(
                (stem_w + bowl_r_outer, bowl_cy),
                (stem_w, H - 2 * bowl_r_outer)
            )
            .lineTo(W, 0)
            .close()
            .extrude(extrude_depth)
        )
    
        # --- Debug: Step 3 ---
        bb3 = outer_face.val().BoundingBox()
        print(f"[Step 3 - Outer extrude] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Outer extrude] Expected: ~{W} x {H} x {extrude_depth}")
        vol3 = outer_face.val().Volume()
        print(f"[Step 3 - Outer extrude] Volume: {vol3:.2f}")
        print(f"[Step 3 - Outer extrude] Faces: {outer_face.faces().size()}")
        print(f"[Step 3 - Outer extrude] {'PASS' if abs(bb3.xlen - W) < 1.0 and abs(bb3.ylen - H) < 1.0 and abs(bb3.zlen - extrude_depth) < 0.1 else 'MISMATCH'}")
    
        # --- Step 4: Cut the inner bowl from the extruded shape ---
        # Create the inner bowl as a solid to cut
        inner_cutter = (
            cq.Workplane("XY")
            .moveTo(stem_w, inner_top_y)
            .threePointArc(
                (inner_mid_x, bowl_cy),
                (stem_w, inner_bot_y)
            )
            .lineTo(stem_w, inner_top_y)
            .close()
            .extrude(extrude_depth)
        )
    
        # --- Debug: Step 4 ---
        bb4 = inner_cutter.val().BoundingBox()
        print(f"[Step 4 - Inner cutter] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        vol4 = inner_cutter.val().Volume()
        print(f"[Step 4 - Inner cutter] Volume: {vol4:.2f}")
        print(f"[Step 4 - Inner cutter] {'PASS' if bb4.xlen > 0 and bb4.ylen > 0 else 'MISMATCH: inner cutter has zero dimension'}")
    
        # --- Step 5: Boolean cut to create the R with bowl opening ---
        result = outer_face.cut(inner_cutter)
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        vol5 = result.val().Volume()
        print(f"[Step 5 - R shape] BoundingBox: x={bb5.xlen:.2f}, y={bb5.ylen:.2f}, z={bb5.zlen:.2f}")
        print(f"[Step 5 - R shape] Volume after cut: {vol5:.2f}")
        print(f"[Step 5 - R shape] Volume reduction: {vol3 - vol5:.2f} (should be ~{vol4:.2f})")
        print(f"[Step 5 - R shape] Faces: {result.faces().size()}")
        print(f"[Step 5 - R shape] {'PASS' if vol5 < vol3 and vol5 > 0 else 'MISMATCH: volume not reduced or zero'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box checks
        final_bb = result.val().BoundingBox()
        assert abs(final_bb.xlen - W) < TOL, f"X extent: expected ~{W}, got {final_bb.xlen:.3f}"
        assert abs(final_bb.ylen - H) < TOL, f"Y extent: expected ~{H}, got {final_bb.ylen:.3f}"
        assert abs(final_bb.zlen - extrude_depth) < TOL, f"Z extent: expected {extrude_depth}, got {final_bb.zlen:.3f}"
    
        # Volume: should be less than outer solid (bowl was cut out)
        final_vol = result.val().Volume()
        assert final_vol > 0, f"Volume must be positive, got {final_vol:.3f}"
        assert final_vol < vol3, f"Volume after cut ({final_vol:.2f}) should be less than outer solid ({vol3:.2f})"
    
        # The cut should have removed approximately the inner bowl volume
        vol_removed = vol3 - final_vol
        assert vol_removed > 0, f"Volume removed should be positive, got {vol_removed:.3f}"
        assert abs(vol_removed - vol4) / vol4 < 0.15, f"Volume removed ({vol_removed:.2f}) should be close to inner cutter volume ({vol4:.2f})"
    
        # Face count: should have more than 6 (not a simple box) due to curved bowl
        face_count = result.faces().size()
        assert face_count > 6, f"Face count should be > 6 for R shape, got {face_count}"
    
        # Should have cylindrical faces from the bowl arcs
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Should have at least 2 cylindrical faces (inner/outer bowl), got {cyl_faces}"
    
        # The shape should span from z=0 to z=extrude_depth
        assert abs(final_bb.zmin) < TOL, f"Z min should be ~0, got {final_bb.zmin:.3f}"
        assert abs(final_bb.zmax - extrude_depth) < TOL, f"Z max should be ~{extrude_depth}, got {final_bb.zmax:.3f}"
    
        # The shape should start at x=0 (left edge of stem)
        assert abs(final_bb.xmin) < TOL, f"X min should be ~0, got {final_bb.xmin:.3f}"
    
        # The shape should start at y=0 (bottom of R)
        assert abs(final_bb.ymin) < TOL, f"Y min should be ~0, got {final_bb.ymin:.3f}"
    
        print(f"\n[Final Verification] ALL ASSERTIONS PASSED")
        print(f"[Final Verification] R shape: {W}mm wide x {H}mm tall x {extrude_depth}mm deep")
        print(f"[Final Verification] Volume: {final_vol:.2f} mm³")
        print(f"[Final Verification] Faces: {face_count}, Cylindrical faces: {cyl_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520638/gpt_generated.stl')
