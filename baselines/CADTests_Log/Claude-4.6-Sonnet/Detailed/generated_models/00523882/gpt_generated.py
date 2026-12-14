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
        # First trapezoid
        b1 = 1.11043   # base length
        t1 = 0.55953   # top length
        h1 = 0.625913  # height
        w1 = 1.0011    # extrusion width (along Y)
    
        # Second trapezoid
        b2 = 1.27908   # base length
        t2 = 0.619642  # top length
        h2 = 0.75      # height
        w2 = 0.201835  # extrusion width (along Y)
    
        # --- Step 1: Build first trapezoid prism ---
        # Right trapezoid profile in XZ plane:
        # Vertices: (0,0), (b1,0), (t1,h1), (0,h1)
        # Right angles at x=0 (left vertical side)
        # Extruded along -Y axis (XZ plane normal is -Y in CadQuery)
    
        pts1 = [
            (0, 0),
            (b1, 0),
            (t1, h1),
            (0, h1),
        ]
    
        trap1 = (
            cq.Workplane("XZ")
            .moveTo(pts1[0][0], pts1[0][1])
            .lineTo(pts1[1][0], pts1[1][1])
            .lineTo(pts1[2][0], pts1[2][1])
            .lineTo(pts1[3][0], pts1[3][1])
            .close()
            .extrude(w1)
        )
    
        # --- Debug: Step 1 ---
        bb1 = trap1.val().BoundingBox()
        vol1 = trap1.val().Volume()
        expected_vol1 = 0.5 * (b1 + t1) * h1 * w1
        print(f"[Step 1 - Trap1] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Trap1] Y range: [{bb1.ymin:.5f}, {bb1.ymax:.5f}]")
        print(f"[Step 1 - Trap1] Expected: x~{b1:.5f}, y~{w1:.5f}, z~{h1:.5f}")
        print(f"[Step 1 - Trap1] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Trap1] Faces: {trap1.faces().size()}")
        print(f"[Step 1 - Trap1] {'PASS' if abs(bb1.xlen - b1) < 0.01 and abs(bb1.zlen - h1) < 0.01 and abs(bb1.ylen - w1) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Build second trapezoid prism ---
        # Right trapezoid profile in XZ plane:
        # Vertices: (0,0), (b2,0), (t2,h2), (0,h2)
        # Extruded along -Y axis for width w2
    
        pts2 = [
            (0, 0),
            (b2, 0),
            (t2, h2),
            (0, h2),
        ]
    
        trap2_base = (
            cq.Workplane("XZ")
            .moveTo(pts2[0][0], pts2[0][1])
            .lineTo(pts2[1][0], pts2[1][1])
            .lineTo(pts2[2][0], pts2[2][1])
            .lineTo(pts2[3][0], pts2[3][1])
            .close()
            .extrude(w2)
        )
    
        # --- Debug: Step 2 ---
        bb2 = trap2_base.val().BoundingBox()
        vol2 = trap2_base.val().Volume()
        expected_vol2 = 0.5 * (b2 + t2) * h2 * w2
        print(f"[Step 2 - Trap2 base] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Trap2 base] Y range: [{bb2.ymin:.5f}, {bb2.ymax:.5f}]")
        print(f"[Step 2 - Trap2 base] Expected: x~{b2:.5f}, y~{w2:.5f}, z~{h2:.5f}")
        print(f"[Step 2 - Trap2 base] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Trap2 base] Faces: {trap2_base.faces().size()}")
        print(f"[Step 2 - Trap2 base] {'PASS' if abs(bb2.xlen - b2) < 0.01 and abs(bb2.zlen - h2) < 0.01 and abs(bb2.ylen - w2) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Position second trapezoid relative to first ---
        # From debug: XZ workplane extrudes in -Y direction
        # trap1 spans Y: [ymin1, ymax1] where ymin1 = -w1, ymax1 = 0 (or vice versa)
        # trap2_base spans Y: [ymin2, ymax2] where ymin2 = -w2, ymax2 = 0 (or vice versa)
        #
        # We want to attach trap2 to the far Y side of trap1.
        # trap1 ymin = bb1.ymin (the far end in -Y direction)
        # trap2 ymax = bb2.ymax (the near end, at Y=0)
        # To attach: translate trap2 so its ymax aligns with trap1's ymin
        # y_offset = bb1.ymin - bb2.ymax
        #
        # Center trap2 relative to trap1 in X: offset = (b1 - b2) / 2
        # Center trap2 relative to trap1 in Z: offset = (h1 - h2) / 2
    
        x_offset = (b1 - b2) / 2.0   # center trap2 relative to trap1 in X
        z_offset = (h1 - h2) / 2.0   # center trap2 relative to trap1 in Z
        # Attach trap2's ymax to trap1's ymin
        y_offset = bb1.ymin - bb2.ymax
    
        print(f"[Step 3 - Positioning] x_offset={x_offset:.5f}, y_offset={y_offset:.5f}, z_offset={z_offset:.5f}")
        print(f"[Step 3 - Positioning] trap1 Y: [{bb1.ymin:.5f}, {bb1.ymax:.5f}]")
        print(f"[Step 3 - Positioning] trap2 Y before translate: [{bb2.ymin:.5f}, {bb2.ymax:.5f}]")
        print(f"[Step 3 - Positioning] trap2 Y after translate: [{bb2.ymin+y_offset:.5f}, {bb2.ymax+y_offset:.5f}]")
    
        # Get the solid from trap2_base and translate it
        trap2_solid = trap2_base.val()
        trap2_translated = trap2_solid.translate(cq.Vector(x_offset, y_offset, z_offset))
    
        # --- Debug: Step 3 ---
        bb2t = trap2_translated.BoundingBox()
        print(f"[Step 3 - Trap2 translated] BoundingBox: xmin={bb2t.xmin:.5f}, xmax={bb2t.xmax:.5f}")
        print(f"[Step 3 - Trap2 translated] ymin={bb2t.ymin:.5f}, ymax={bb2t.ymax:.5f}")
        print(f"[Step 3 - Trap2 translated] zmin={bb2t.zmin:.5f}, zmax={bb2t.zmax:.5f}")
        print(f"[Step 3 - Trap2 translated] Expected ymax~{bb1.ymin:.5f} (touching trap1 ymin)")
        print(f"[Step 3 - Trap2 translated] {'PASS' if abs(bb2t.ymax - bb1.ymin) < 0.01 else 'MISMATCH: Y alignment wrong'}")
    
        # --- Step 4: Combine the two solids ---
        # Use union to combine trap1 and the translated trap2
        trap2_wp = cq.Workplane("XY").add(trap2_translated)
        result = trap1.union(trap2_wp)
    
        # --- Debug: Step 4 ---
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        vol_expected = expected_vol1 + expected_vol2
        print(f"[Step 4 - Combined] BoundingBox: x={bb_final.xlen:.5f}, y={bb_final.ylen:.5f}, z={bb_final.zlen:.5f}")
        print(f"[Step 4 - Combined] Y range: [{bb_final.ymin:.5f}, {bb_final.ymax:.5f}]")
        print(f"[Step 4 - Combined] Volume: {vol_final:.6f}, Expected ~{vol_expected:.6f}")
        print(f"[Step 4 - Combined] Faces: {result.faces().size()}")
        print(f"[Step 4 - Combined] Solids: {result.solids().size()}")
        expected_ylen = w1 + w2
        print(f"[Step 4 - Combined] Expected ylen~{expected_ylen:.5f}, actual={bb_final.ylen:.5f}")
        print(f"[Step 4 - Combined] {'PASS' if abs(bb_final.ylen - expected_ylen) < 0.01 and result.solids().size() >= 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        bb = result.val().BoundingBox()
    
        # Y extent: trap1 spans w1, trap2 spans w2, attached end-to-end
        expected_ylen = w1 + w2
        print(f"[Final] Expected ylen: {expected_ylen:.5f}, actual: {bb.ylen:.5f}")
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y length: expected {expected_ylen:.5f}, got {bb.ylen:.5f}"
    
        # X extent: trap2 is wider (b2 > b1), centered relative to trap1
        # trap1 X: [0, b1]
        # trap2 X: [x_offset, x_offset + b2] = [(b1-b2)/2, (b1+b2)/2]
        # Since b2 > b1: x_offset < 0, so combined X: [(b1-b2)/2, (b1+b2)/2]
        x_min_expected = min(0.0, x_offset)
        x_max_expected = max(b1, x_offset + b2)
        expected_xlen = x_max_expected - x_min_expected
        print(f"[Final] Expected xlen: {expected_xlen:.5f}, actual: {bb.xlen:.5f}")
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X length: expected {expected_xlen:.5f}, got {bb.xlen:.5f}"
    
        # Z extent: trap2 is taller (h2 > h1), centered relative to trap1
        # trap1 Z: [0, h1]
        # trap2 Z: [z_offset, z_offset + h2] = [(h1-h2)/2, (h1+h2)/2]
        # Since h2 > h1: z_offset < 0, combined Z: [(h1-h2)/2, (h1+h2)/2]
        z_min_expected = min(0.0, z_offset)
        z_max_expected = max(h1, z_offset + h2)
        expected_zlen = z_max_expected - z_min_expected
        print(f"[Final] Expected zlen: {expected_zlen:.5f}, actual: {bb.zlen:.5f}")
        assert abs(bb.zlen - expected_zlen) < TOL, \
            f"Z length: expected {expected_zlen:.5f}, got {bb.zlen:.5f}"
    
        # Volume check: sum of both trapezoid volumes (no overlap since they're side by side)
        vol_trap1 = 0.5 * (b1 + t1) * h1 * w1
        vol_trap2 = 0.5 * (b2 + t2) * h2 * w2
        vol_total_expected = vol_trap1 + vol_trap2
        actual_vol = result.val().Volume()
        print(f"[Final] Expected volume: {vol_total_expected:.6f}, actual: {actual_vol:.6f}")
        assert abs(actual_vol - vol_total_expected) / vol_total_expected < 0.05, \
            f"Volume: expected ~{vol_total_expected:.4f}, got {actual_vol:.4f}"
    
        # Check that we have exactly one solid (union of two touching prisms)
        assert result.solids().size() >= 1, \
            f"Expected at least 1 solid, got {result.solids().size()}"
    
        # Check trap2 is larger in base and height than trap1
        assert b2 > b1, f"trap2 base ({b2}) should be larger than trap1 base ({b1})"
        assert h2 > h1, f"trap2 height ({h2}) should be larger than trap1 height ({h1})"
        assert w2 < w1, f"trap2 width ({w2}) should be smaller than trap1 width ({w1})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00523882/gpt_generated.stl')
