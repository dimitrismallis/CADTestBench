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
        # Vertical section: tall and wide
        vert_height = 50.0   # total height of vertical section
        vert_width  = 20.0   # width of vertical section
    
        # Horizontal section: significantly smaller
        horiz_width  = 30.0  # how far the foot extends to the right
        horiz_height = 10.0  # height of the horizontal foot (much smaller than vert_height)
    
        # Extrude depth
        depth = 15.0
    
        # Curve sag on the left side of the vertical section
        # The left edge will be a slight arc (sagitta = sag)
        sag = 5.0  # how much the left side bows outward (to the left)
    
        # --- Step 1: Build the L-shaped profile as a closed wire ---
        # Coordinate layout (XY plane, looking from front):
        #
        #   (0, vert_height)  ---- (vert_width, vert_height)
        #        |  (curved left)          |
        #        |                         |
        #   (0, horiz_height) -- (vert_width, horiz_height)
        #                                  |
        #   (horiz_width+vert_width, horiz_height)
        #        |
        #   (horiz_width+vert_width, 0)
        #        |
        #   (0, 0)  <-- bottom-left
        #
        # The left edge of the vertical section (from (0,0) to (0, vert_height))
        # will be replaced by a sagittaArc that bows to the left (negative X direction)
    
        # Define key points
        p_bl  = (0, 0)                                    # bottom-left
        p_br  = (vert_width + horiz_width, 0)             # bottom-right of foot
        p_fr  = (vert_width + horiz_width, horiz_height)  # top-right of foot
        p_fi  = (vert_width, horiz_height)                # inner corner (foot meets vertical)
        p_tr  = (vert_width, vert_height)                 # top-right of vertical
        p_tl  = (0, vert_height)                          # top-left of vertical
    
        # Build the profile using Workplane 2D drawing
        # Start at bottom-left, go clockwise
        profile = (
            cq.Workplane("XY")
            .moveTo(*p_bl)
            .lineTo(*p_br)          # bottom edge of foot (right)
            .lineTo(*p_fr)          # right edge of foot (up)
            .lineTo(*p_fi)          # top of foot going left to inner corner
            .lineTo(*p_tr)          # right edge of vertical section (up)
            .lineTo(*p_tl)          # top edge of vertical section (left)
            .sagittaArc(p_bl, -sag) # curved left edge back to start (bows left, negative sag)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wires = profile.wires().size()
        print(f"[Step 1 - Profile] Wire count: {wires} (expected: 1)")
        print(f"[Step 1 - Profile] {'PASS' if wires >= 1 else 'MISMATCH: no wires found'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected approx: x~{vert_width+horiz_width:.1f}, y~{vert_height:.1f}, z~{depth:.1f}")
        vol = result.val().Volume()
        # Approximate volume: L-shape area * depth
        # L area = vertical rect + horizontal rect
        vert_area  = vert_width * vert_height
        horiz_area = horiz_width * horiz_height
        # The arc adds a bit of extra area (bows outward)
        approx_area = vert_area + horiz_area
        approx_vol  = approx_area * depth
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}")
        print(f"[Step 2 - Extrude] Approx expected (no curve): {approx_vol:.2f}")
        print(f"[Step 2 - Extrude] Face count: {result.faces().size()}")
        print(f"[Step 2 - Extrude] {'PASS' if vol > approx_vol * 0.8 else 'MISMATCH: volume too small'}")
    
        # --- Debug: Detailed face analysis ---
        planar_faces = result.faces("%Plane").size()
        curved_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Faces] Planar faces: {planar_faces}")
        print(f"[Step 2 - Faces] Cylindrical faces: {curved_faces} (expected: 1 for the arc side)")
        print(f"[Step 2 - Faces] {'PASS' if curved_faces >= 1 else 'MISMATCH: no curved face found'}")
    
        # --- Final object verification ---
        TOL = 0.5  # tolerance for bounding box checks
    
        bb = result.val().BoundingBox()
        total_x = vert_width + horiz_width
        total_y = vert_height
    
        # Bounding box: X should span the full foot width, Y the full vertical height
        # The arc bows outward (negative X), so xlen may be slightly larger than total_x
        assert bb.xlen >= total_x - TOL, \
            f"X span too small: expected >= {total_x - TOL:.2f}, got {bb.xlen:.2f}"
        assert abs(bb.ylen - total_y) < TOL + sag, \
            f"Y span wrong: expected ~{total_y:.2f}, got {bb.ylen:.2f}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z span (depth) wrong: expected {depth:.2f}, got {bb.zlen:.2f}"
    
        # Volume: should be larger than the rectangular L (due to arc bulge) but not too large
        vol = result.val().Volume()
        min_vol = approx_vol * 0.9   # at least 90% of rectangular estimate
        max_vol = approx_vol * 1.5   # at most 150% (arc adds area)
        assert vol > min_vol, \
            f"Volume too small: expected > {min_vol:.2f}, got {vol:.2f}"
        assert vol < max_vol, \
            f"Volume too large: expected < {max_vol:.2f}, got {vol:.2f}"
    
        # Must have at least one curved (cylindrical) face from the arc
        curved_count = result.faces("%Cylinder").size()
        assert curved_count >= 1, \
            f"Expected at least 1 cylindrical face (arc side), got {curved_count}"
    
        # Must have planar faces (front, back, top, bottom, inner corner faces)
        planar_count = result.faces("%Plane").size()
        assert planar_count >= 5, \
            f"Expected at least 5 planar faces, got {planar_count}"
    
        # The object should be a single solid
        solid_count = result.solids().size()
        assert solid_count == 1, \
            f"Expected 1 solid, got {solid_count}"
    
        # Check the L-shape: a point inside the vertical section should be inside the solid
        mid_vert = cq.Vector(vert_width / 2, vert_height / 2, depth / 2)
        assert result.val().isInside(mid_vert), \
            f"Point in vertical section {mid_vert} should be inside the solid"
    
        # Check the L-shape: a point inside the horizontal foot should be inside the solid
        mid_horiz = cq.Vector(vert_width + horiz_width / 2, horiz_height / 2, depth / 2)
        assert result.val().isInside(mid_horiz), \
            f"Point in horizontal foot {mid_horiz} should be inside the solid"
    
        # Check the L-shape: a point in the "missing" corner (above foot, right of vertical) should be OUTSIDE
        outside_pt = cq.Vector(vert_width + horiz_width / 2, horiz_height + 5, depth / 2)
        assert not result.val().isInside(outside_pt), \
            f"Point in missing corner {outside_pt} should be OUTSIDE the solid"
    
        print("\n[Final Verification] All assertions passed!")
        print(f"  Bounding box: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm")
        print(f"  Volume: {vol:.2f} mm³")
        print(f"  Planar faces: {planar_count}, Cylindrical faces: {curved_count}")
        print(f"  Solid count: {solid_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00995733/gpt_generated.stl')
