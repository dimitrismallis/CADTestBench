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
        rect_w = 0.399631   # rectangle width (long dimension)
        rect_h = 0.091591   # rectangle height (short dimension)
        extrude_d = 0.133054
        semi_hex_len = (2.0 / 3.0) * rect_w   # length along the long edge
        semi_hex_max_w = 0.188808              # max protrusion width
    
        print(f"[Params] rect_w={rect_w}, rect_h={rect_h}, extrude_d={extrude_d}")
        print(f"[Params] semi_hex_len={semi_hex_len:.6f}, semi_hex_max_w={semi_hex_max_w}")
    
        # --- Step 1: Build the combined 2D profile ---
        # Rectangle occupies: x in [0, rect_w], y in [0, rect_h]
        # Semi-hexagon attaches to the BOTTOM edge (y=0), from x=0 to x=semi_hex_len
        # Semi-hexagon protrudes downward (negative y direction)
        # 
        # Semi-hexagon shape (half hexagon, 4 vertices forming trapezoid):
        # A regular hexagon cut in half along its long axis:
        # Base corners: (0, 0) and (semi_hex_len, 0)
        # The semi-hex has angled sides at 60 degrees
        # For a semi-hexagon: if base = L, then the two upper points are at
        # x = L/4 and x = 3L/4, y = -semi_hex_max_w (protrusion)
        # Actually for a true semi-hexagon (half of regular hexagon cut along diameter):
        # The shape has 4 vertices: two at base, two at the "equator"
        # But the "equator" of a regular hexagon is the same as the diameter
        # Let me use a 5-point semi-hexagon (pointed): 
        # (0,0) -> (semi_hex_len/4, -semi_hex_max_w) -> (3*semi_hex_len/4, -semi_hex_max_w) -> (semi_hex_len, 0)
        # with a flat top at -semi_hex_max_w
        # This gives a trapezoid shape (4 points + base = 4 edges)
    
        # Semi-hexagon vertices (trapezoid, protrudes in -Y from y=0):
        # The "semi-hexagon" is a trapezoid where:
        # - base = semi_hex_len (at y=0)
        # - top = semi_hex_len/2 (at y=-semi_hex_max_w)
        # - sides at 60 degrees
    
        # For a regular hexagon with "radius" r:
        # The half-hexagon has base = r*sqrt(3), height = r
        # So if max_w (height) = 0.188808, then r = 0.188808
        # base = 0.188808 * sqrt(3) = 0.326... but we need base = 0.266421
        # So it's not a regular hexagon - just use the given dimensions
    
        # Semi-hexagon as trapezoid:
        # base at y=0: from x=0 to x=semi_hex_len
        # top at y=-semi_hex_max_w: from x=semi_hex_len/4 to x=3*semi_hex_len/4
        # (top width = semi_hex_len/2)
    
        sh_x0 = 0.0
        sh_x1 = semi_hex_len
        sh_top_x0 = semi_hex_len / 4.0
        sh_top_x1 = 3.0 * semi_hex_len / 4.0
        sh_y_base = 0.0
        sh_y_top = -semi_hex_max_w
    
        print(f"[Step 1] Semi-hex vertices: ({sh_x0},{sh_y_base}), ({sh_top_x0},{sh_y_top}), ({sh_top_x1},{sh_y_top}), ({sh_x1},{sh_y_base})")
    
        # Build the combined profile using a closed wire
        # Profile vertices (counter-clockwise):
        # Start at bottom-left of rectangle (0, 0)
        # Go along bottom edge to semi_hex_len (where semi-hex starts/ends)
        # Then continue to right end of rectangle
        # Go up rect_h
        # Go back left along top
        # Come back down
        # Then trace the semi-hexagon going down
    
        # Combined profile (all in XY plane):
        # Rectangle corners: (0,0), (rect_w, 0), (rect_w, rect_h), (0, rect_h)
        # Semi-hex protrudes below y=0 from x=0 to x=semi_hex_len
    
        # Vertices in order (CCW when viewed from +Z):
        # (0, 0) -> semi-hex goes DOWN first, then back up to (semi_hex_len, 0)
        # then along bottom to (rect_w, 0)
        # then up to (rect_w, rect_h)
        # then left to (0, rect_h)
        # then down to (0, 0)
    
        pts = [
            (0.0, 0.0),                          # P0: bottom-left of rect / start of semi-hex
            (sh_top_x0, sh_y_top),               # P1: semi-hex lower-left
            (sh_top_x1, sh_y_top),               # P2: semi-hex lower-right
            (sh_x1, sh_y_base),                  # P3: end of semi-hex / on bottom edge
            (rect_w, 0.0),                        # P4: bottom-right of rect
            (rect_w, rect_h),                     # P5: top-right of rect
            (0.0, rect_h),                        # P6: top-left of rect
        ]
    
        print(f"[Step 1] Profile vertices: {pts}")
    
        # Build the profile as a closed wire using Workplane
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .close()
            .extrude(extrude_d)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 1 - Extrude] BoundingBox: x=[{bb.xmin:.4f},{bb.xmax:.4f}] xlen={bb.xlen:.4f}")
        print(f"[Step 1 - Extrude] BoundingBox: y=[{bb.ymin:.4f},{bb.ymax:.4f}] ylen={bb.ylen:.4f}")
        print(f"[Step 1 - Extrude] BoundingBox: z=[{bb.zmin:.4f},{bb.zmax:.4f}] zlen={bb.zlen:.4f}")
        print(f"[Step 1 - Extrude] Volume: {vol:.6f}")
    
        # Expected bounding box:
        exp_xlen = rect_w   # 0.399631
        exp_ylen = rect_h + semi_hex_max_w  # 0.091591 + 0.188808 = 0.280399
        exp_zlen = extrude_d  # 0.133054
        print(f"[Step 1 - Extrude] Expected xlen={exp_xlen:.4f}, ylen={exp_ylen:.4f}, zlen={exp_zlen:.4f}")
        print(f"[Step 1 - Extrude] xlen {'PASS' if abs(bb.xlen - exp_xlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Extrude] ylen {'PASS' if abs(bb.ylen - exp_ylen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Extrude] zlen {'PASS' if abs(bb.zlen - exp_zlen) < 0.001 else 'MISMATCH'}")
    
        # Face count: 
        # Bottom face (complex polygon), top face (same), 
        # 7 side faces (one per edge of the profile)
        face_count = result.faces().size()
        print(f"[Step 1 - Extrude] Face count: {face_count} (expected: 9 = 2 end caps + 7 sides)")
    
        # Volume estimate: rect area + trapezoid area, times extrude depth
        rect_area = rect_w * rect_h
        trap_area = 0.5 * (sh_x1 + (sh_top_x1 - sh_top_x0)) * semi_hex_max_w
        total_area = rect_area + trap_area
        exp_vol = total_area * extrude_d
        print(f"[Step 1 - Extrude] Expected volume: {exp_vol:.6f} (rect_area={rect_area:.6f}, trap_area={trap_area:.6f})")
        print(f"[Step 1 - Extrude] Volume {'PASS' if abs(vol - exp_vol) / exp_vol < 0.05 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb.xlen - rect_w) < TOL, f"X extent: expected {rect_w}, got {bb.xlen}"
        assert abs(bb.xmin - 0.0) < TOL, f"X min: expected 0.0, got {bb.xmin}"
        assert abs(bb.xmax - rect_w) < TOL, f"X max: expected {rect_w}, got {bb.xmax}"
    
        assert abs(bb.ymin - (-semi_hex_max_w)) < TOL, f"Y min: expected {-semi_hex_max_w}, got {bb.ymin}"
        assert abs(bb.ymax - rect_h) < TOL, f"Y max: expected {rect_h}, got {bb.ymax}"
        assert abs(bb.ylen - (rect_h + semi_hex_max_w)) < TOL, f"Y extent: expected {rect_h + semi_hex_max_w}, got {bb.ylen}"
    
        assert abs(bb.zlen - extrude_d) < TOL, f"Z extent: expected {extrude_d}, got {bb.zlen}"
    
        # Volume check
        rect_area = rect_w * rect_h
        trap_area = 0.5 * (sh_x1 + (sh_top_x1 - sh_top_x0)) * semi_hex_max_w
        exp_vol = (rect_area + trap_area) * extrude_d
        assert abs(vol - exp_vol) / exp_vol < 0.02, f"Volume: expected {exp_vol:.6f}, got {vol:.6f}"
    
        # Face count: 2 end caps + 7 side faces = 9
        assert result.faces().size() == 9, f"Face count: expected 9, got {result.faces().size()}"
    
        # The semi-hex protrudes below y=0
        assert result.val().isInside((sh_top_x0 + 0.01, sh_y_top + 0.01, extrude_d / 2)), \
            "Point inside semi-hex region should be inside solid"
    
        # The rectangle region should be solid
        assert result.val().isInside((rect_w - 0.01, rect_h / 2, extrude_d / 2)), \
            "Point inside rectangle region should be inside solid"
    
        # The region beyond semi-hex on bottom should NOT be inside
        assert not result.val().isInside((rect_w - 0.01, -semi_hex_max_w / 2, extrude_d / 2)), \
            "Point below rectangle but beyond semi-hex should be outside solid"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00996368/gpt_generated.stl')
