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
        W = 100.0          # rectangle width
        H = W / 20.0       # rectangle height = 5
        S1 = W / 2.0       # square 1 side = 50
        S2 = S1 - 5.0      # square 2 side = 45 (slightly smaller)
        DEPTH = 20.0 * W   # extrusion depth = 2000
    
        print(f"[Params] W={W}, H={H}, S1={S1}, S2={S2}, DEPTH={DEPTH}")
    
        # --- Profile vertices (closed polygon, XY plane) ---
        # Rectangle: x=[0,W], y=[0,H]
        # Square 1:  x=[W-S1, W] = [50,100], y=[H, H+S1] = [5,55]
        #            bottom-right=(100,5)=top-right of rect ✓
        #            bottom-left=(50,5) on vertical x=W/2=50 ✓
        # Square 2:  x=[W-S2, W] = [55,100], y=[H+S1, H+S1+S2] = [55,100]
        #            bottom-right=(100,55)=top-right of Square1 ✓
    
        # Closed profile vertices (counterclockwise):
        pts = [
            (0,    0),          # 0: bottom-left of rectangle
            (W,    0),          # 1: bottom-right of rectangle
            (W,    H),          # 2: top-right of rectangle = bottom-right of Square1
            (W,    H + S1),     # 3: top-right of Square1 = bottom-right of Square2
            (W,    H + S1 + S2),# 4: top-right of Square2
            (W - S2, H + S1 + S2), # 5: top-left of Square2
            (W - S2, H + S1),   # 6: bottom-left of Square2 = top-right of step
            (W - S1, H + S1),   # 7: top-left of Square1
            (W - S1, H),        # 8: bottom-left of Square1
            (0,    H),          # 9: top-left of rectangle
        ]
    
        print(f"[Profile] Vertices:")
        for i, p in enumerate(pts):
            print(f"  {i}: {p}")
    
        # --- Step 1: Build the 2D profile as a closed wire ---
        profile = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .lineTo(pts[7][0], pts[7][1])
            .lineTo(pts[8][0], pts[8][1])
            .lineTo(pts[9][0], pts[9][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = profile.val()
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - Profile Wire] BoundingBox: x=[{bb_wire.xmin:.2f},{bb_wire.xmax:.2f}], y=[{bb_wire.ymin:.2f},{bb_wire.ymax:.2f}]")
        print(f"[Step 1 - Profile Wire] Expected xlen={W:.1f}, ylen={H+S1+S2:.1f}")
        print(f"[Step 1 - Profile Wire] xlen={bb_wire.xlen:.2f}, ylen={bb_wire.ylen:.2f}")
        xlen_ok = abs(bb_wire.xlen - W) < 0.01
        ylen_ok = abs(bb_wire.ylen - (H + S1 + S2)) < 0.01
        print(f"[Step 1 - Profile Wire] {'PASS' if xlen_ok and ylen_ok else 'MISMATCH: wire bounds wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(DEPTH)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.2f},{bb.xmax:.2f}], y=[{bb.ymin:.2f},{bb.ymax:.2f}], z=[{bb.zmin:.2f},{bb.zmax:.2f}]")
        print(f"[Step 2 - Extrude] xlen={bb.xlen:.2f} (expected {W:.1f})")
        print(f"[Step 2 - Extrude] ylen={bb.ylen:.2f} (expected {H+S1+S2:.1f})")
        print(f"[Step 2 - Extrude] zlen={bb.zlen:.2f} (expected {DEPTH:.1f})")
    
        # Compute expected volume:
        # Profile area = rectangle + square1 + square2
        rect_area = W * H
        sq1_area  = S1 * S1
        sq2_area  = S2 * S2
        profile_area = rect_area + sq1_area + sq2_area
        expected_vol = profile_area * DEPTH
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected {expected_vol:.2f})")
        vol_ok = abs(actual_vol - expected_vol) / expected_vol < 0.01
        print(f"[Step 2 - Extrude] {'PASS' if vol_ok else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - W) < TOL, f"X extent: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - (H + S1 + S2)) < TOL, f"Y extent: expected {H+S1+S2}, got {bb.ylen}"
        assert abs(bb.zlen - DEPTH) < TOL, f"Z extent (depth): expected {DEPTH}, got {bb.zlen}"
    
        # Origin alignment
        assert abs(bb.xmin - 0) < TOL, f"xmin: expected 0, got {bb.xmin}"
        assert abs(bb.ymin - 0) < TOL, f"ymin: expected 0, got {bb.ymin}"
        assert abs(bb.zmin - 0) < TOL, f"zmin: expected 0, got {bb.zmin}"
    
        # Volume check
        rect_area = W * H
        sq1_area  = S1 * S1
        sq2_area  = S2 * S2
        profile_area = rect_area + sq1_area + sq2_area
        expected_vol = profile_area * DEPTH
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # The profile is an L-staircase shape — not a simple box
        # Check that the solid does NOT fill the full bounding box
        full_box_vol = W * (H + S1 + S2) * DEPTH
        assert actual_vol < full_box_vol, \
            f"Volume should be less than full bounding box: {full_box_vol:.2f}, got {actual_vol:.2f}"
    
        # Check a point inside the solid (center of rectangle region)
        solid_shape = result.val()
        pt_in_rect = cq.Vector(W/2, H/2, DEPTH/2)
        assert solid_shape.isInside(pt_in_rect), \
            f"Point {pt_in_rect} should be inside solid (rectangle region)"
    
        # Check a point inside Square 1 region
        pt_in_sq1 = cq.Vector(W - S1/2, H + S1/2, DEPTH/2)
        assert solid_shape.isInside(pt_in_sq1), \
            f"Point {pt_in_sq1} should be inside solid (Square 1 region)"
    
        # Check a point inside Square 2 region
        pt_in_sq2 = cq.Vector(W - S2/2, H + S1 + S2/2, DEPTH/2)
        assert solid_shape.isInside(pt_in_sq2), \
            f"Point {pt_in_sq2} should be inside solid (Square 2 region)"
    
        # Check a point that should be OUTSIDE (left of Square 1, above rectangle)
        pt_outside = cq.Vector(W/4, H + S1/2, DEPTH/2)
        assert not solid_shape.isInside(pt_outside), \
            f"Point {pt_outside} should be OUTSIDE solid (left of Square 1)"
    
        # Check a point that should be OUTSIDE (left of Square 2, between sq1 top and sq2 top)
        pt_outside2 = cq.Vector(W/4, H + S1 + S2/2, DEPTH/2)
        assert not solid_shape.isInside(pt_outside2), \
            f"Point {pt_outside2} should be OUTSIDE solid (left of Square 2)"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997040/gpt_generated.stl')
