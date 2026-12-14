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
        R = 5.0          # bulb circle radius
        W = 4.0          # rectangle width
        H = 28.0         # rectangle height (7 × W)
        depth = 3.0      # extrusion depth
        hole_r = 0.8     # small hole radius near top
        hole_dist_from_top = 3.0  # hole center distance from top edge
    
        hw = W / 2.0     # half-width = 2.0
    
        # Circle center at origin (0, 0)
        # Rectangle: width W, height H, bottom at y=0 (touching circle center level),
        # centered in X → spans x=[-hw, hw], y=[0, H]
        # This way the rectangle bottom edge passes through the circle center,
        # and the circle bulges below. The bottom of rectangle "touches" the circle.
        rect_bottom_y = 0.0
        rect_top_y = H          # y = 28.0
    
        # Hole center: near top of rectangle
        hole_cx = 0.0
        hole_cy = rect_top_y - hole_dist_from_top   # y = 25.0
    
        # Bounding box:
        # x: circle dominates → [-R, R] = [-5, 5] → xlen = 2*R = 10? No...
        # Actually the rectangle is narrower (W=4) than circle diameter (2R=10)
        # So x extent = 2*R = 10 from the circle
        # y: from -R (bottom of circle) to rect_top_y = H
        # ylen = H + R = 28 + 5 = 33
        full_xlen = 2 * R        # = 10.0
        full_ylen = H + R        # = 33.0
    
        print(f"[Params] R={R}, W={W}, H={H}, hw={hw}")
        print(f"[Params] rect_bottom_y={rect_bottom_y}, rect_top_y={rect_top_y}")
        print(f"[Params] hole center=({hole_cx}, {hole_cy}), hole_r={hole_r}")
        print(f"[Params] H/W ratio = {H/W} (expected 7)")
        print(f"[Params] Expected bbox: x={full_xlen}, y={full_ylen}, z={depth}")
    
        # --- Step 1: Create the circle (bulb) extruded solid ---
        # Circle centered at (0, 0), radius R
        bulb = (
            cq.Workplane("XY")
            .circle(R)
            .extrude(depth)
        )
    
        bb = bulb.val().BoundingBox()
        print(f"[Step 1 - Bulb] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Bulb] Expected: x={2*R:.3f}, y={2*R:.3f}, z={depth:.3f}")
        print(f"[Step 1 - Bulb] PASS: {abs(bb.xlen-2*R)<0.1 and abs(bb.ylen-2*R)<0.1 and abs(bb.zlen-depth)<0.1}")
    
        # --- Step 2: Create the rectangle (stem) extruded solid ---
        # Rectangle centered in X at x=0, bottom at y=0, top at y=H
        # centered=(True, False, False) → centered in X, starts at y=0, starts at z=0
        stem = (
            cq.Workplane("XY")
            .box(W, H, depth, centered=(True, False, False))
        )
    
        bb = stem.val().BoundingBox()
        print(f"[Step 2 - Stem] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 2 - Stem] Expected: x={W:.3f}, y={H:.3f}, z={depth:.3f}")
        print(f"[Step 2 - Stem] PASS: {abs(bb.xlen-W)<0.1 and abs(bb.ylen-H)<0.1 and abs(bb.zlen-depth)<0.1}")
    
        # --- Step 3: Union bulb and stem ---
        body = bulb.union(stem)
    
        bb = body.val().BoundingBox()
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 3 - Union] Expected: x={full_xlen:.3f}, y={full_ylen:.3f}, z={depth:.3f}")
        print(f"[Step 3 - Union] xlen PASS: {abs(bb.xlen - full_xlen) < 0.1}")
        print(f"[Step 3 - Union] ylen PASS: {abs(bb.ylen - full_ylen) < 0.1}")
        print(f"[Step 3 - Union] zlen PASS: {abs(bb.zlen - depth) < 0.1}")
        vol_union = body.val().Volume()
        circle_area = math.pi * R**2
        rect_area = W * H
        # Overlap: rectangle overlaps circle in region x=[-hw,hw], y=[0, rect_bot_on_circle]
        # rect_bot_on_circle at x=±hw: y_intersect = sqrt(R^2 - hw^2)
        y_intersect = math.sqrt(R**2 - hw**2)
        # Overlap area = rectangle strip from y=0 to y=y_intersect, width W
        # minus the two circular segments outside the rectangle in that strip
        # Actually overlap = area inside both circle and rectangle
        # = integral from x=-hw to hw of min(sqrt(R^2-x^2), y_intersect) dx ... complex
        # Simpler: use inclusion-exclusion: union = circle + rect - intersection
        # intersection = area of circle sector + rectangle strip
        # Let's just check volume is reasonable
        approx_union_vol = (circle_area + rect_area) * depth  # upper bound (no overlap subtracted)
        print(f"[Step 3 - Union] Volume: {vol_union:.3f}, upper bound: {approx_union_vol:.3f}")
        print(f"[Step 3 - Union] Volume reasonable: {vol_union < approx_union_vol}")
    
        # --- Step 4: Cut the hole near the top of the stem ---
        result = (
            body
            .faces(">Z")
            .workplane()
            .center(hole_cx, hole_cy)
            .circle(hole_r)
            .cutThruAll()
        )
    
        bb = result.val().BoundingBox()
        print(f"[Step 4 - Hole cut] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        vol = result.val().Volume()
        hole_area = math.pi * hole_r**2
        print(f"[Step 4 - Hole cut] Volume: {vol:.3f} (should be union vol - hole vol)")
        print(f"[Step 4 - Hole cut] Hole removed vol: {vol_union - vol:.3f}, expected: {hole_area*depth:.3f}")
        print(f"[Step 4 - Hole cut] Hole vol PASS: {abs((vol_union - vol) - hole_area*depth) < 0.5}")
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 4 - Hole cut] Face count: {face_count}")
        print(f"[Step 4 - Hole cut] Cylindrical faces: {cyl_faces} (expected >=2)")
    
        # Containment checks
        solid = result.val()
        hole_pt  = cq.Vector(hole_cx, hole_cy, depth / 2.0)
        bulb_pt  = cq.Vector(0.0, -R + 1.0, depth / 2.0)
        stem_pt  = cq.Vector(0.0, H / 2.0, depth / 2.0)
        outside_pt = cq.Vector(R + 1.0, 0.0, depth / 2.0)  # outside circle
        print(f"[Step 4 - Hole cut] Hole point inside solid: {solid.isInside(hole_pt)} (expected False)")
        print(f"[Step 4 - Hole cut] Bulb point inside solid: {solid.isInside(bulb_pt)} (expected True)")
        print(f"[Step 4 - Hole cut] Stem point inside solid: {solid.isInside(stem_pt)} (expected True)")
        print(f"[Step 4 - Hole cut] Outside point inside solid: {solid.isInside(outside_pt)} (expected False)")
    
        # --- Final object verification ---
        TOL = 0.1
    
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - full_xlen) < TOL, \
            f"X extent: expected {full_xlen}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - full_ylen) < TOL, \
            f"Y extent: expected {full_ylen:.3f}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z extent: expected {depth}, got {bb.zlen:.3f}"
    
        # Volume: union minus hole
        vol = result.val().Volume()
        expected_vol = vol_union - hole_area * depth
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f}"
    
        # Cylindrical faces: at least 2 (bulb surface + hole)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 2, \
            f"Expected >=2 cylindrical faces (bulb + hole), got {cyl_count}"
    
        # Hole: point at hole center must be outside solid
        solid = result.val()
        hole_inside = solid.isInside(cq.Vector(hole_cx, hole_cy, depth / 2.0))
        assert not hole_inside, \
            f"Hole center should be outside solid, but isInside={hole_inside}"
    
        # Bulb: point inside bulb must be inside solid
        bulb_inside = solid.isInside(cq.Vector(0.0, -R + 1.0, depth / 2.0))
        assert bulb_inside, \
            f"Bulb interior point should be inside solid, but isInside={bulb_inside}"
    
        # Stem: point in middle of stem must be inside solid
        stem_inside = solid.isInside(cq.Vector(0.0, H / 2.0, depth / 2.0))
        assert stem_inside, \
            f"Stem interior point should be inside solid, but isInside={stem_inside}"
    
        # Outside: point outside circle must be outside solid
        outside_inside = solid.isInside(cq.Vector(R + 1.0, 0.0, depth / 2.0))
        assert not outside_inside, \
            f"Point outside circle should be outside solid, but isInside={outside_inside}"
    
        # H/W ratio
        assert abs(H / W - 7.0) < 0.01, \
            f"H/W ratio should be 7, got {H/W:.4f}"
    
        # Hole is near top of stem
        assert hole_cy < rect_top_y, \
            f"Hole should be below top of stem: hole_cy={hole_cy}, rect_top_y={rect_top_y}"
        assert hole_cy > rect_top_y - 5.0, \
            f"Hole should be near top of stem: hole_cy={hole_cy}, rect_top_y={rect_top_y}"
    
        # Bounding box y-range: bottom of circle at -R, top of stem at H
        assert abs(bb.ymin - (-R)) < TOL, \
            f"Y min: expected {-R}, got {bb.ymin:.3f}"
        assert abs(bb.ymax - rect_top_y) < TOL, \
            f"Y max: expected {rect_top_y}, got {bb.ymax:.3f}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998074/gpt_generated.stl')
