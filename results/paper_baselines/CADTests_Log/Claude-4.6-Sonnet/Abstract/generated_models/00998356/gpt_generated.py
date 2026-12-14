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
        base_width = 60.0       # width of the triangle base
        height = 80.0           # height of the triangle
        fillet_r = 6.0          # fillet radius for bottom corners
        hole_r = 2.0            # radius of small holes
        extrude_h = 8.0         # extrusion height
    
        # Triangle vertices (isosceles, centered on X axis):
        # Bottom-left: (-base_width/2, 0)
        # Bottom-right: (base_width/2, 0)
        # Apex: (0, height)
        bx = base_width / 2.0   # 30
    
        # Top cut: horizontal line at y = height - top_cut_height
        top_cut_height = 20.0   # y-level of the cut from apex
        cut_y = height - top_cut_height  # y = 60
    
        # x at cut_y on left side: x = -bx + bx*(cut_y/height) = bx*(cut_y/height - 1)
        cut_x = bx * (cut_y / height - 1.0)  # = 30*(60/80 - 1) = 30*(-0.25) = -7.5
        cut_x_left = cut_x       # -7.5
        cut_x_right = -cut_x     # 7.5
    
        print(f"[Params] base_width={base_width}, height={height}, fillet_r={fillet_r}")
        print(f"[Params] top_cut_height={top_cut_height}, cut_y={cut_y}")
        print(f"[Params] cut_x_left={cut_x_left}, cut_x_right={cut_x_right}")
        print(f"[Params] hole_r={hole_r}, extrude_h={extrude_h}")
    
        # --- Step 1: Build the truncated isosceles triangle profile using Sketch API ---
        # Points:
        P1 = (-bx, 0.0)              # bottom-left  (-30, 0)
        P2 = (bx, 0.0)               # bottom-right ( 30, 0)
        P3 = (cut_x_right, cut_y)    # top-right    ( 7.5, 60)
        P4 = (cut_x_left, cut_y)     # top-left     (-7.5, 60)
    
        print(f"[Step 1] Polygon vertices: P1={P1}, P2={P2}, P3={P3}, P4={P4}")
    
        # Build sketch with segments and fillet bottom corners
        s = (
            cq.Sketch()
            .segment(P1, P2, tag="base")          # bottom edge
            .segment(P2, P3, tag="right_side")    # right side
            .segment(P3, P4, tag="top_edge")      # top cut edge
            .segment(P4, P1, tag="left_side")     # left side
            .assemble(tag="face")
            .reset()
            .vertices("<Y")                        # select bottom vertices (min Y)
            .fillet(fillet_r)
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Truncated triangle sketch with bottom fillets created")
    
        # --- Step 2: Add holes near each corner ---
        # Hole positions: near bottom-left, bottom-right, and near top edge center
        hole_offset = 8.0  # distance from corner toward center
    
        # Bottom-left hole: move inward from P1
        h1_x = P1[0] + hole_offset + fillet_r * 0.5
        h1_y = P1[1] + hole_offset
    
        # Bottom-right hole: symmetric
        h2_x = P2[0] - hole_offset - fillet_r * 0.5
        h2_y = P2[1] + hole_offset
    
        # Top hole: near the top edge, centered
        h3_x = (P3[0] + P4[0]) / 2.0  # center of top edge = 0
        h3_y = cut_y - hole_offset      # slightly below top edge
    
        print(f"[Step 2] Hole positions: h1=({h1_x:.2f},{h1_y:.2f}), h2=({h2_x:.2f},{h2_y:.2f}), h3=({h3_x:.2f},{h3_y:.2f})")
    
        # Add holes to sketch
        s = (
            s.reset()
            .push([(h1_x, h1_y)])
            .circle(hole_r, mode="s")
            .reset()
            .push([(h2_x, h2_y)])
            .circle(hole_r, mode="s")
            .reset()
            .push([(h3_x, h3_y)])
            .circle(hole_r, mode="s")
        )
    
        # --- Debug: Step 2 ---
        print(f"[Step 2 - Holes] Three holes added to sketch")
    
        # --- Step 3: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_h)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        mid_z = extrude_h / 2.0
    
        print(f"[Step 3 - Extrude] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 3 - Extrude] Volume: {vol:.2f}")
        print(f"[Step 3 - Extrude] Total faces: {face_count}")
        print(f"[Step 3 - Extrude] Cylindrical faces: {cyl_faces}")
    
        # The fillet on bottom corners reduces X extent below base_width=60
        # The actual X extent will be less than 60 due to corner rounding
        # Verify Z height is correct
        print(f"[Step 3 - Extrude] Z check: {bb.zlen:.3f} (expect {extrude_h})")
        print(f"[Step 3 - Extrude] {'PASS' if abs(bb.zlen - extrude_h) < 0.1 else 'MISMATCH: Z height wrong'}")
    
        # X should be less than base_width due to fillets, but more than base_width - 2*fillet_r*2
        x_min_expected = base_width - 4 * fillet_r  # conservative lower bound
        print(f"[Step 3 - Extrude] X width: {bb.xlen:.3f} (expect between {x_min_expected:.1f} and {base_width:.1f})")
        print(f"[Step 3 - Extrude] {'PASS' if x_min_expected <= bb.xlen <= base_width else 'MISMATCH: X width out of range'}")
    
        # Y should be approximately cut_y (60)
        print(f"[Step 3 - Extrude] Y check: {bb.ylen:.3f} (expect ~{cut_y})")
        print(f"[Step 3 - Extrude] {'PASS' if abs(bb.ylen - cut_y) < 1.0 else 'MISMATCH: Y height wrong'}")
    
        # Cylindrical faces: at least 5 (3 holes + 2 bottom fillets)
        print(f"[Step 3 - Extrude] Cyl faces: {cyl_faces} (expect >= 5)")
        print(f"[Step 3 - Extrude] {'PASS' if cyl_faces >= 5 else 'MISMATCH: not enough cylindrical faces'}")
    
        # Check holes by probing: points inside holes should be outside the solid
        solid = result.val()
        p_h1 = cq.Vector(h1_x, h1_y, mid_z)
        p_h2 = cq.Vector(h2_x, h2_y, mid_z)
        p_h3 = cq.Vector(h3_x, h3_y, mid_z)
    
        h1_inside = solid.isInside(p_h1)
        h2_inside = solid.isInside(p_h2)
        h3_inside = solid.isInside(p_h3)
        print(f"[Step 3 - Holes check] h1 center inside solid: {h1_inside} (expect False)")
        print(f"[Step 3 - Holes check] h2 center inside solid: {h2_inside} (expect False)")
        print(f"[Step 3 - Holes check] h3 center inside solid: {h3_inside} (expect False)")
        print(f"[Step 3 - Holes check] {'PASS' if not h1_inside and not h2_inside and not h3_inside else 'MISMATCH: hole centers should be outside solid'}")
    
        # Check that body center is inside solid
        body_center = cq.Vector(0, cut_y / 2.0, mid_z)
        body_inside = solid.isInside(body_center)
        print(f"[Step 3 - Body check] Body center inside solid: {body_inside} (expect True)")
        print(f"[Step 3 - Body check] {'PASS' if body_inside else 'MISMATCH: body center should be inside solid'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        solid = result.val()
        mid_z = extrude_h / 2.0
    
        # Z height must be exactly extrude_h
        assert abs(bb.zlen - extrude_h) < TOL, \
            f"Z height: expected {extrude_h}, got {bb.zlen:.3f}"
    
        # Z bounds
        assert bb.zmin >= -TOL, \
            f"Z min should be ~0, got {bb.zmin:.3f}"
        assert abs(bb.zmax - extrude_h) < TOL, \
            f"Z max should be ~{extrude_h}, got {bb.zmax:.3f}"
    
        # X width: fillet reduces corners, so xlen < base_width
        # Lower bound: base_width - 4*fillet_r (conservative)
        x_min_expected = base_width - 4 * fillet_r  # 60 - 24 = 36
        assert bb.xlen <= base_width + TOL, \
            f"X width should be <= {base_width}, got {bb.xlen:.3f}"
        assert bb.xlen >= x_min_expected, \
            f"X width should be >= {x_min_expected} (after fillets), got {bb.xlen:.3f}"
    
        # Y extent: from ~0 to cut_y
        assert bb.ymax > cut_y - TOL, \
            f"Y max should be ~{cut_y}, got {bb.ymax:.3f}"
        assert bb.ymin < TOL, \
            f"Y min should be ~0, got {bb.ymin:.3f}"
        assert abs(bb.ylen - cut_y) < 1.0, \
            f"Y length should be ~{cut_y}, got {bb.ylen:.3f}"
    
        # Volume: positive and reasonable
        assert vol > 0, f"Volume must be positive, got {vol:.3f}"
    
        # Rough volume estimate: trapezoid area * height (before holes and fillets)
        top_edge_w = cut_x_right - cut_x_left  # 15
        trap_area = 0.5 * (base_width + top_edge_w) * cut_y  # 0.5*(60+15)*60 = 2250
        hole_area = 3 * math.pi * hole_r ** 2
        approx_vol_upper = trap_area * extrude_h          # no holes, no fillets removed
        approx_vol_lower = (trap_area - hole_area) * extrude_h * 0.5  # conservative lower
        print(f"[Final] Volume bounds: [{approx_vol_lower:.1f}, {approx_vol_upper:.1f}], actual: {vol:.2f}")
        assert vol < approx_vol_upper * 1.05, \
            f"Volume too large: {vol:.2f} vs upper estimate {approx_vol_upper:.2f}"
        assert vol > approx_vol_lower, \
            f"Volume too small: {vol:.2f} vs lower estimate {approx_vol_lower:.2f}"
    
        # Cylindrical faces: at least 5 (3 holes + 2 bottom fillets)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 5, \
            f"Expected >= 5 cylindrical faces (3 holes + 2 fillets), got {cyl_count}"
    
        # Holes: centers should be outside solid
        assert not solid.isInside(cq.Vector(h1_x, h1_y, mid_z)), \
            f"Hole 1 center should be outside solid"
        assert not solid.isInside(cq.Vector(h2_x, h2_y, mid_z)), \
            f"Hole 2 center should be outside solid"
        assert not solid.isInside(cq.Vector(h3_x, h3_y, mid_z)), \
            f"Hole 3 center should be outside solid"
    
        # Body interior should be inside solid
        assert solid.isInside(cq.Vector(0, cut_y / 2.0, mid_z)), \
            f"Body center should be inside solid"
    
        # Symmetry: center of mass X should be ~0 (symmetric shape)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1.0, \
            f"Center of mass X should be ~0 (symmetric), got {com.x:.3f}"
    
        # Verify holes go all the way through (faces intersected by line through hole)
        # A vertical line through h1 should intersect exactly 2 faces (top and bottom of hole)
        faces_through_h1 = solid.facesIntersectedByLine(
            (h1_x, h1_y, -1.0), (0, 0, 1)
        )
        print(f"[Final] Faces intersected by line through h1: {len(faces_through_h1)} (expect 0 - hole goes through)")
        # Through-hole means the line passes through empty space, so 0 solid faces intersected
        # Actually it should intersect the cylindrical wall... let's just check it's a through hole
        # by verifying top and bottom of hole are outside solid
        assert not solid.isInside(cq.Vector(h1_x, h1_y, 0.1)), \
            f"Hole 1 bottom should be outside solid"
        assert not solid.isInside(cq.Vector(h1_x, h1_y, extrude_h - 0.1)), \
            f"Hole 1 top should be outside solid"
    
        print(f"[Final] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        print(f"[Final] All assertions passed!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998356/gpt_generated.stl')
