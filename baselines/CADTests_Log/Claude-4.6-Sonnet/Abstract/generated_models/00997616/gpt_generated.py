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
        rect_w = 60.0    # rectangle width (longer edge)
        rect_h = 40.0    # rectangle height
        tri_h  = 25.0    # height of isosceles triangle on top
        cut_s  = 10.0    # size of corner triangle cutouts
        extrude_d = 5.0  # extrusion depth
    
        # Half-dimensions
        hw = rect_w / 2  # 30
        hh = rect_h / 2  # 20
    
        # --- Step 1: Build the pentagon-like 2D profile as a closed wire ---
        # Vertices of the full shape (before corner cuts), going CCW:
        # Bottom-left: (-hw, -hh)
        # Bottom-right: (hw, -hh)
        # Right: (hw, hh)
        # Apex: (0, hh + tri_h)
        # Left: (-hw, hh)
        # With corner cutouts at bottom-left and bottom-right:
        # Bottom-left corner cut: remove triangle of size cut_s
        #   Instead of going to (-hw, -hh), we go:
        #   (-hw + cut_s, -hh) → (-hw, -hh + cut_s)
        # Bottom-right corner cut: remove triangle of size cut_s
        #   Instead of going to (hw, -hh), we go:
        #   (hw - cut_s, -hh) → (hw, -hh + cut_s)
    
        # Full vertex list (CCW from bottom-left cut start):
        # 1. (-hw + cut_s, -hh)       bottom edge left start
        # 2. (hw - cut_s,  -hh)       bottom edge right end
        # 3. (hw,          -hh + cut_s) right side bottom (after cut)
        # 4. (hw,          hh)         top-right of rectangle
        # 5. (0,           hh + tri_h) apex of triangle
        # 6. (-hw,         hh)         top-left of rectangle
        # 7. (-hw,         -hh + cut_s) left side bottom (after cut)
        # back to 1
    
        pts = [
            (-hw + cut_s, -hh),
            ( hw - cut_s, -hh),
            ( hw,         -hh + cut_s),
            ( hw,          hh),
            ( 0,           hh + tri_h),
            (-hw,          hh),
            (-hw,         -hh + cut_s),
        ]
    
        # Build the sketch using Sketch API
        s = (
            cq.Sketch()
            .polygon(pts, mode="a")
        )
    
        # --- Debug: Step 1 - Sketch polygon ---
        # We can't directly inspect a Sketch easily, so let's extrude temporarily to check
        temp = cq.Workplane("XY").placeSketch(s).extrude(1.0)
        bb = temp.val().BoundingBox()
        print(f"[Step 1 - Sketch polygon] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Sketch polygon] Expected x={rect_w:.2f}, y={rect_h + tri_h:.2f}, z=1.00")
        print(f"[Step 1 - Sketch polygon] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 1 - Sketch polygon] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        x_ok = abs(bb.xlen - rect_w) < 0.1
        y_ok = abs(bb.ylen - (rect_h + tri_h)) < 0.1
        print(f"[Step 1 - Sketch polygon] {'PASS' if x_ok and y_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_d)
    
        # --- Debug: Step 2 - Extrude ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected x={rect_w:.2f}, y={rect_h + tri_h:.2f}, z={extrude_d:.2f}")
        vol = result.val().Volume()
        # Compute expected area of the 2D profile
        # Full rectangle area: rect_w * rect_h = 60*40 = 2400
        # Triangle on top: 0.5 * rect_w * tri_h = 0.5*60*25 = 750
        # Two corner cutouts: 2 * 0.5 * cut_s * cut_s = 2 * 0.5 * 100 = 100
        area_rect = rect_w * rect_h
        area_tri  = 0.5 * rect_w * tri_h
        area_cuts = 2 * 0.5 * cut_s * cut_s
        expected_area = area_rect + area_tri - area_cuts
        expected_vol  = expected_area * extrude_d
        print(f"[Step 2 - Extrude] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] Area components: rect={area_rect:.1f}, tri={area_tri:.1f}, cuts=-{area_cuts:.1f}, total={expected_area:.1f}")
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # Pentagon-like shape: 7 side edges + 2 flat faces (top/bottom) = 9 faces
        # The polygon has 7 vertices → 7 edges → 7 side faces + 2 flat = 9
        print(f"[Step 2 - Extrude] Expected faces: 9 (7 sides + top + bottom)")
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.01
        bb_ok  = abs(bb.xlen - rect_w) < 0.1 and abs(bb.ylen - (rect_h + tri_h)) < 0.1 and abs(bb.zlen - extrude_d) < 0.1
        print(f"[Step 2 - Extrude] {'PASS' if vol_ok and bb_ok else 'MISMATCH: check volume or bounding box'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - rect_w) < TOL, \
            f"X extent: expected {rect_w}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - (rect_h + tri_h)) < TOL, \
            f"Y extent: expected {rect_h + tri_h}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_d) < TOL, \
            f"Z extent: expected {extrude_d}, got {bb.zlen:.4f}"
    
        # Volume check
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {vol:.2f}"
    
        # Face count: 7-sided polygon → 7 lateral faces + 2 flat = 9
        fc = result.faces().size()
        assert fc == 9, f"Face count: expected 9, got {fc}"
    
        # Top face should be at z = extrude_d
        top_bb = result.faces(">Z").val().BoundingBox()
        assert abs(top_bb.zmax - extrude_d) < TOL, \
            f"Top face Z: expected {extrude_d}, got {top_bb.zmax:.4f}"
    
        # Bottom face should be at z = 0
        bot_bb = result.faces("<Z").val().BoundingBox()
        assert abs(bot_bb.zmin - 0.0) < TOL, \
            f"Bottom face Z: expected 0.0, got {bot_bb.zmin:.4f}"
    
        # The apex of the triangle should be at y = hh + tri_h = 45
        assert abs(bb.ymax - (hh + tri_h)) < TOL, \
            f"Y max (apex): expected {hh + tri_h:.2f}, got {bb.ymax:.4f}"
    
        # The bottom of the shape should be at y = -hh = -20
        assert abs(bb.ymin - (-hh)) < TOL, \
            f"Y min (bottom): expected {-hh:.2f}, got {bb.ymin:.4f}"
    
        # Check symmetry: center of bounding box should be at x=0
        cx = (bb.xmin + bb.xmax) / 2
        assert abs(cx) < TOL, \
            f"X center (symmetry): expected 0.0, got {cx:.4f}"
    
        # Verify corner cutouts exist: check that corners (-30,-20) and (30,-20) are NOT inside
        solid = result.val()
        bl_corner = cq.Vector(-hw, -hh, extrude_d / 2)
        br_corner = cq.Vector( hw, -hh, extrude_d / 2)
        assert not solid.isInside(bl_corner), \
            f"Bottom-left corner should be cut out but is inside the solid"
        assert not solid.isInside(br_corner), \
            f"Bottom-right corner should be cut out but is inside the solid"
    
        # Verify interior points ARE inside
        center_pt = cq.Vector(0, 0, extrude_d / 2)
        assert solid.isInside(center_pt), \
            f"Center point should be inside the solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997616/gpt_generated.stl')
