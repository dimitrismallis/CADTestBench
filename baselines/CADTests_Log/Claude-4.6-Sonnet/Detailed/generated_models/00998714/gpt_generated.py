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
        side = 0.929516
        h = side * math.sqrt(3) / 2  # height of equilateral triangle ≈ 0.804984
        diam = 0.619677
        radius = diam / 2  # ≈ 0.309839
        extrude_h = 0.3
    
        # Centroid divides height: 1/3 from base, 2/3 from apex
        top_y = h / 3        # y of top edge (above centroid) ≈ 0.268328
        bot_y = -2 * h / 3   # y of bottom apex (below centroid) ≈ -0.536656
    
        print(f"[Params] side={side}, h={h:.6f}, radius={radius:.6f}")
        print(f"[Params] top_y={top_y:.6f}, bot_y={bot_y:.6f}")
        print(f"[Params] Triangle vertices: ({-side/2:.4f},{top_y:.4f}), ({side/2:.4f},{top_y:.4f}), (0,{bot_y:.4f})")
    
        # The semicircle (r=0.309839) is wider than the triangle near the apex.
        # The semicircle intersects the triangle sides at t=r/side=1/3 from apex.
        # Intersection y = bot_y + h/3 = -top_y = -0.268328
        # After cut, the solid's y range is [-top_y, top_y], so ylen = 2*top_y = 2*h/3
        t_intersect = radius / side  # = 1/3
        y_intersect = bot_y + h * t_intersect  # = -top_y
        print(f"[Params] Semicircle intersects triangle sides at t={t_intersect:.4f}, y={y_intersect:.6f}")
        print(f"[Params] After cut: ylen = {top_y - y_intersect:.6f} = 2*top_y = {2*top_y:.6f}")
    
        # Expected volumes:
        # Triangle area
        tri_area = (math.sqrt(3)/4) * side**2
        # Intersection area (analytically computed):
        # Part 1: triangle tip from bot_y to y_intersect = side*h/18
        tip_area = side * h / 18
        # Part 2: circular segment from y_intersect to bot_y+radius
        # integral from h/3 to r of 2*sqrt(r^2 - u^2) du
        # = 2*(r^2*pi/4 - (h/3*side/6 + r^2*pi/3)/2)
        r2 = radius**2
        seg_area = 2 * (r2 * math.pi / 4 - (h/3 * side/6 + r2 * math.pi/3) / 2)
        intersection_area = tip_area + seg_area
        expected_vol = (tri_area - intersection_area) * extrude_h
        print(f"[Params] tri_area={tri_area:.6f}, tip_area={tip_area:.6f}, seg_area={seg_area:.6f}")
        print(f"[Params] intersection_area={intersection_area:.6f}, expected_vol={expected_vol:.6f}")
    
        # --- Step 1a: Build the full equilateral triangle and extrude ---
        TL = (-side/2, top_y)
        TR = ( side/2, top_y)
        B  = (0.0,     bot_y)
    
        triangle_solid = (
            cq.Workplane("XY")
            .moveTo(B[0], B[1])
            .lineTo(TR[0], TR[1])
            .lineTo(TL[0], TL[1])
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1a ---
        bb = triangle_solid.val().BoundingBox()
        expected_tri_vol = tri_area * extrude_h
        print(f"[Step 1a - Triangle] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1a - Triangle] Volume: {triangle_solid.val().Volume():.6f}, expected: {expected_tri_vol:.6f}")
        print(f"[Step 1a - Triangle] {'PASS' if abs(triangle_solid.val().Volume() - expected_tri_vol) / expected_tri_vol < 0.01 else 'MISMATCH: triangle volume wrong'}")
    
        # --- Step 1b: Create the semicircle cutout cylinder ---
        # Semicircle: center at (0, bot_y), upper half (arc goes up into triangle)
        # Profile: from (-r, bot_y) arc through (0, bot_y+r) to (r, bot_y), close with line
        sc_left  = (-radius, bot_y)
        sc_right = ( radius, bot_y)
        sc_top   = (0.0, bot_y + radius)
    
        semi_cutter = (
            cq.Workplane("XY")
            .moveTo(sc_left[0], sc_left[1])
            .threePointArc(sc_top, sc_right)
            .lineTo(sc_left[0], sc_left[1])
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1b ---
        bb_sc = semi_cutter.val().BoundingBox()
        semi_area = math.pi * radius**2 / 2
        expected_semi_vol = semi_area * extrude_h
        print(f"[Step 1b - Semicircle cutter] BoundingBox: x={bb_sc.xlen:.4f}, y={bb_sc.ylen:.4f}, z={bb_sc.zlen:.4f}")
        print(f"[Step 1b - Semicircle cutter] Volume: {semi_cutter.val().Volume():.6f}, expected: {expected_semi_vol:.6f}")
        print(f"[Step 1b - Semicircle cutter] {'PASS' if abs(semi_cutter.val().Volume() - expected_semi_vol) / expected_semi_vol < 0.01 else 'MISMATCH: semicircle volume wrong'}")
    
        # --- Step 2: Cut the semicircle from the triangle ---
        result = triangle_solid.cut(semi_cutter)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        actual_vol = result.val().Volume()
        expected_ylen = 2 * top_y  # = 2*h/3, after cut removes apex
        print(f"[Step 2 - Cut] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Cut] Volume: {actual_vol:.6f}, expected: {expected_vol:.6f}")
        print(f"[Step 2 - Cut] Face count: {result.faces().size()}")
        print(f"[Step 2 - Cut] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 2 - Cut] Volume {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.02 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Cut] x extent: {bb.xlen:.4f} vs side={side:.4f} {'PASS' if abs(bb.xlen - side) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Cut] y extent: {bb.ylen:.4f} vs expected={expected_ylen:.4f} {'PASS' if abs(bb.ylen - expected_ylen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Cut] z extent: {bb.zlen:.4f} vs {extrude_h:.4f} {'PASS' if abs(bb.zlen - extrude_h) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # X extent: full triangle width = side
        assert abs(bb.xlen - side) < TOL, f"X extent: expected {side:.4f}, got {bb.xlen:.4f}"
    
        # Y extent: after cut, bottom is at y_intersect=-top_y, top is at top_y → ylen = 2*top_y
        expected_ylen = 2 * top_y
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y extent: expected {expected_ylen:.4f} (2*h/3), got {bb.ylen:.4f}"
    
        # Z extent: extrusion height
        assert abs(bb.zlen - extrude_h) < TOL, f"Z extent: expected {extrude_h:.4f}, got {bb.zlen:.4f}"
    
        # Volume: analytically computed
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical face from semicircle cutout
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Final] Cylindrical faces: {cyl_faces}")
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1, got {cyl_faces}"
    
        # Face count >= 6 (top, bottom, 2 triangle sides, top edge, curved)
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count >= 6, f"Face count: expected >= 6, got {face_count}"
    
        # Point inside semicircle cutout (above apex, inside arc) should be OUTSIDE solid
        # At (0, bot_y + radius*0.3, extrude_h/2): inside the arc, inside triangle → should be cut
        test_cut = (0.0, bot_y + radius * 0.3, extrude_h / 2)
        solid_shape = result.val()
        is_in_cut = solid_shape.isInside(test_cut)
        print(f"[Final] Point in cutout {test_cut} isInside: {is_in_cut} (expected False)")
        assert not is_in_cut, f"Point {test_cut} should be OUTSIDE solid (in cutout), got isInside=True"
    
        # Point in upper part of triangle should be INSIDE the solid
        test_in = (0.0, top_y * 0.5, extrude_h / 2)
        is_in_body = solid_shape.isInside(test_in)
        print(f"[Final] Point in body {test_in} isInside: {is_in_body} (expected True)")
        assert is_in_body, f"Point {test_in} should be INSIDE solid, got isInside=False"
    
        # Point at the original apex (0, bot_y) should be OUTSIDE (it was the apex, now cut)
        test_apex = (0.0, bot_y + 0.01, extrude_h / 2)
        is_in_apex = solid_shape.isInside(test_apex)
        print(f"[Final] Point near apex {test_apex} isInside: {is_in_apex} (expected False - cut away)")
        assert not is_in_apex, f"Point near apex {test_apex} should be OUTSIDE (cut away), got isInside=True"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998714/gpt_generated.stl')
