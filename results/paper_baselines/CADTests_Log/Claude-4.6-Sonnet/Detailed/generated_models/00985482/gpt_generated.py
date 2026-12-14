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
        length = 0.75
        width = 0.340821
        height = 0.031444
        right_margin = 0.16366
        left_margin = 0.117823
        offset = 0.047166
    
        half_len = length / 2.0       # 0.375
        half_wid = width / 2.0        # 0.170411 (approx)
    
        # --- Step 1: Define outer trapezoid vertices ---
        # Bottom edge: full width at y = -half_wid
        # Top edge: inset by left_margin on left, right_margin on right at y = +half_wid
        bl = (-half_len, -half_wid)                          # bottom-left
        br = ( half_len, -half_wid)                          # bottom-right
        tr = ( half_len - right_margin,  half_wid)           # top-right
        tl = (-half_len + left_margin,   half_wid)           # top-left
    
        print(f"[Step 1 - Outer trapezoid vertices]")
        print(f"  BL={bl}, BR={br}, TR={tr}, TL={tl}")
        print(f"  Bottom width: {br[0]-bl[0]:.6f} (expected {length:.6f})")
        print(f"  Top width: {tr[0]-tl[0]:.6f} (expected {length - left_margin - right_margin:.6f})")
        print(f"  Height (y-span): {half_wid*2:.6f} (expected {width:.6f})")
    
        # --- Step 2: Build outer trapezoid solid ---
        outer = (
            cq.Workplane("XY")
            .moveTo(bl[0], bl[1])
            .lineTo(br[0], br[1])
            .lineTo(tr[0], tr[1])
            .lineTo(tl[0], tl[1])
            .close()
            .extrude(height)
        )
    
        # --- Debug: Step 2 ---
        bb = outer.val().BoundingBox()
        vol = outer.val().Volume()
        expected_vol_approx = 0.5 * (length + (length - left_margin - right_margin)) * width * height
        print(f"\n[Step 2 - Outer solid]")
        print(f"  BBox: x=[{bb.xmin:.4f},{bb.xmax:.4f}] y=[{bb.ymin:.4f},{bb.ymax:.4f}] z=[{bb.zmin:.4f},{bb.zmax:.4f}]")
        print(f"  xlen={bb.xlen:.6f} (expected {length:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected {width:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected {height:.6f})")
        print(f"  Volume: {vol:.8f} (expected approx {expected_vol_approx:.8f})")
        print(f"  Faces: {outer.faces().size()} (expected 6 for a prism)")
        print(f"  {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: bounding box wrong'}")
    
        # --- Step 3: Compute inner trapezoid vertices (offset inward by 0.047166) ---
        # We need to offset each edge inward by `offset` units.
        # The four edges of the outer trapezoid:
        #   Bottom: from BL to BR (normal pointing inward = +Y)
        #   Right:  from BR to TR (normal pointing inward = left/inward)
        #   Top:    from TR to TL (normal pointing inward = -Y)
        #   Left:   from TL to BL (normal pointing inward = right/inward)
        #
        # For each edge, compute the inward unit normal, then offset the edge line.
        # Then find intersections of adjacent offset lines to get inner vertices.
    
        def edge_inward_normal(p1, p2, interior_point):
            """Compute inward unit normal for edge from p1 to p2."""
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            length_e = math.sqrt(dx*dx + dy*dy)
            # Two possible normals: (dy/L, -dx/L) and (-dy/L, dx/L)
            n1 = (dy/length_e, -dx/length_e)
            n2 = (-dy/length_e, dx/length_e)
            # Pick the one pointing toward interior
            mid = ((p1[0]+p2[0])/2, (p1[1]+p2[1])/2)
            # Test which normal points toward interior_point
            dot1 = (interior_point[0]-mid[0])*n1[0] + (interior_point[1]-mid[1])*n1[1]
            if dot1 > 0:
                return n1
            return n2
    
        def line_intersection(p1, d1, p2, d2):
            """Find intersection of two lines: p1 + t*d1 = p2 + s*d2"""
            # Solve: t*d1 - s*d2 = p2 - p1
            # [d1x, -d2x] [t]   [p2x-p1x]
            # [d1y, -d2y] [s] = [p2y-p1y]
            det = d1[0]*(-d2[1]) - (-d2[0])*d1[1]
            if abs(det) < 1e-12:
                return None  # parallel
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            t = (dx*(-d2[1]) - (-d2[0])*dy) / det
            return (p1[0] + t*d1[0], p1[1] + t*d1[1])
    
        # Centroid of outer trapezoid (approximate interior point)
        cx = (bl[0] + br[0] + tr[0] + tl[0]) / 4.0
        cy = (bl[1] + br[1] + tr[1] + tl[1]) / 4.0
        interior = (cx, cy)
    
        # Edges: BL->BR, BR->TR, TR->TL, TL->BL
        edges_outer = [(bl, br), (br, tr), (tr, tl), (tl, bl)]
    
        # Compute offset lines for each edge
        offset_lines = []  # each is (point_on_offset_line, direction_along_edge)
        for (p1, p2) in edges_outer:
            n = edge_inward_normal(p1, p2, interior)
            # Offset point: move p1 inward by offset
            op = (p1[0] + offset*n[0], p1[1] + offset*n[1])
            # Direction along edge
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            L = math.sqrt(dx*dx + dy*dy)
            d = (dx/L, dy/L)
            offset_lines.append((op, d))
    
        # Find inner vertices as intersections of adjacent offset lines
        n_edges = len(offset_lines)
        inner_verts = []
        for i in range(n_edges):
            j = (i + 1) % n_edges
            p1, d1 = offset_lines[i]
            p2, d2 = offset_lines[j]
            pt = line_intersection(p1, d1, p2, d2)
            inner_verts.append(pt)
    
        # inner_verts[0] = intersection of bottom and right offset lines = inner BR
        # inner_verts[1] = intersection of right and top offset lines = inner TR
        # inner_verts[2] = intersection of top and left offset lines = inner TL
        # inner_verts[3] = intersection of left and bottom offset lines = inner BL
        i_br, i_tr, i_tl, i_bl = inner_verts[0], inner_verts[1], inner_verts[2], inner_verts[3]
    
        print(f"\n[Step 3 - Inner trapezoid vertices]")
        print(f"  i_BL={i_bl}, i_BR={i_br}, i_TR={i_tr}, i_TL={i_tl}")
        print(f"  Inner bottom width: {i_br[0]-i_bl[0]:.6f}")
        print(f"  Inner top width: {i_tr[0]-i_tl[0]:.6f}")
        print(f"  Inner height (y-span): {i_tr[1]-i_br[1]:.6f}")
        print(f"  Outer bottom width: {br[0]-bl[0]:.6f}, Outer top width: {tr[0]-tl[0]:.6f}")
        print(f"  {'PASS' if i_br[0]-i_bl[0] < br[0]-bl[0] and i_tr[0]-i_tl[0] < tr[0]-tl[0] else 'MISMATCH: inner not smaller than outer'}")
    
        # --- Step 4: Cut the inner trapezoid hole through the solid ---
        result = (
            outer
            .faces(">Z").workplane()
            .moveTo(i_bl[0], i_bl[1])
            .lineTo(i_br[0], i_br[1])
            .lineTo(i_tr[0], i_tr[1])
            .lineTo(i_tl[0], i_tl[1])
            .close()
            .cutThruAll()
        )
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Volume of inner trapezoid prism
        inner_bottom_w = i_br[0] - i_bl[0]
        inner_top_w = i_tr[0] - i_tl[0]
        inner_h = i_tr[1] - i_br[1]
        inner_vol = 0.5 * (inner_bottom_w + inner_top_w) * inner_h * height
        expected_vol = expected_vol_approx - inner_vol
        print(f"\n[Step 4 - After cutting hole]")
        print(f"  BBox: x=[{bb.xmin:.4f},{bb.xmax:.4f}] y=[{bb.ymin:.4f},{bb.ymax:.4f}] z=[{bb.zmin:.4f},{bb.zmax:.4f}]")
        print(f"  xlen={bb.xlen:.6f} (expected {length:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected {width:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected {height:.6f})")
        print(f"  Volume: {vol:.8f}")
        print(f"  Expected approx volume: {expected_vol:.8f}")
        print(f"  Faces: {result.faces().size()} (expected 10 for trapezoid with trapezoidal hole)")
        print(f"  {'PASS' if vol < expected_vol_approx and vol > 0 else 'MISMATCH: volume unexpected'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box should match outer trapezoid
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Volume should be less than outer solid (hole removed material)
        outer_vol = outer.val().Volume()
        result_vol = result.val().Volume()
        assert result_vol < outer_vol, f"Result volume {result_vol} should be less than outer volume {outer_vol}"
        assert result_vol > 0, f"Result volume should be positive, got {result_vol}"
    
        # Volume should be roughly outer - inner
        vol_ratio = result_vol / outer_vol
        assert 0.1 < vol_ratio < 0.99, f"Volume ratio {vol_ratio:.4f} seems unreasonable"
    
        # Face count: outer trapezoid prism has 6 faces, adding a trapezoidal hole adds 4 more side faces + 2 top/bottom rings
        # Total should be 10 faces (6 outer + 4 inner walls, top and bottom each become annular but still 2 planar faces)
        # Actually: 2 planar top/bottom + 4 outer sides + 4 inner sides = 10
        face_count = result.faces().size()
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        # The hole should be present: check that a point at the center of the trapezoid is NOT inside the solid
        center_x = (i_bl[0] + i_br[0] + i_tr[0] + i_tl[0]) / 4.0
        center_y = (i_bl[1] + i_br[1] + i_tr[1] + i_tl[1]) / 4.0
        center_z = height / 2.0
        hole_center = cq.Vector(center_x, center_y, center_z)
        solid_shape = result.val()
        is_inside = solid_shape.isInside(hole_center)
        assert not is_inside, f"Center of hole {hole_center} should NOT be inside the solid"
    
        # A point on the outer rim should be inside
        rim_x = (bl[0] + tl[0]) / 2.0 + offset / 2.0  # left side, between outer and inner
        rim_y = 0.0
        rim_z = height / 2.0
        rim_point = cq.Vector(rim_x, rim_y, rim_z)
        is_rim_inside = solid_shape.isInside(rim_point)
        assert is_rim_inside, f"Point on rim {rim_point} should be inside the solid"
    
        print(f"\n[Final verification] All assertions passed!")
        print(f"  Volume: {result_vol:.8f} ({vol_ratio*100:.1f}% of outer solid)")
        print(f"  Faces: {face_count}")
        print(f"  Hole center is inside: {is_inside} (expected False)")
        print(f"  Rim point is inside: {is_rim_inside} (expected True)")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00985482/gpt_generated.stl')
