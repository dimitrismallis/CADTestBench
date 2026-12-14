import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # -----------------------------------------------------------------------
        # Step 1: First right trapezoid profile and extrusion
        # Right trapezoid: right angles at bottom-left and top-left
        # Vertices: (0,0), (10,0), (10,8), (0,5)
        # Extrude 10mm in Z
        # -----------------------------------------------------------------------
        trap1_pts = [(0, 0), (10, 0), (10, 8), (0, 5)]
    
        trap1 = (
            cq.Workplane("XY")
            .moveTo(trap1_pts[0][0], trap1_pts[0][1])
            .lineTo(trap1_pts[1][0], trap1_pts[1][1])
            .lineTo(trap1_pts[2][0], trap1_pts[2][1])
            .lineTo(trap1_pts[3][0], trap1_pts[3][1])
            .close()
            .extrude(10)
        )
    
        # --- Debug: Step 1 ---
        bb1 = trap1.val().BoundingBox()
        vol1 = trap1.val().Volume()
        expected_area1 = 0.5 * (5 + 8) * 10  # trapezoid area = 0.5*(a+b)*h
        expected_vol1 = expected_area1 * 10
        print(f"[Step 1 - Trap1] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Trap1] Expected bbox: x=10, y=8, z=10")
        print(f"[Step 1 - Trap1] Volume: {vol1:.2f}, Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Trap1] Faces: {trap1.faces().size()}")
        print(f"[Step 1 - Trap1] {'PASS' if abs(bb1.xlen - 10) < 0.1 and abs(bb1.ylen - 8) < 0.1 and abs(bb1.zlen - 10) < 0.1 else 'MISMATCH: bbox wrong'}")
        print(f"[Step 1 - Trap1] Volume {'PASS' if abs(vol1 - expected_vol1) < 1.0 else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # Step 2: Second right trapezoid — slightly larger, substantially less extruded
        # Slightly larger: vertices (0,0), (12,0), (12,10), (0,6)
        # Extrude 3mm (substantially less than 10mm)
        # Attach to the right side of trap1: the right face is at x=10
        # The second trapezoid will be placed so its left edge starts at x=10
        # We build it in the XY plane then translate it to x=10
        # -----------------------------------------------------------------------
        trap2_pts = [(0, 0), (12, 0), (12, 10), (0, 6)]
        extrude2 = 3  # substantially less than 10
    
        trap2 = (
            cq.Workplane("XY")
            .moveTo(trap2_pts[0][0], trap2_pts[0][1])
            .lineTo(trap2_pts[1][0], trap2_pts[1][1])
            .lineTo(trap2_pts[2][0], trap2_pts[2][1])
            .lineTo(trap2_pts[3][0], trap2_pts[3][1])
            .close()
            .extrude(extrude2)
        )
    
        # --- Debug: Step 2 (before translation) ---
        bb2 = trap2.val().BoundingBox()
        vol2 = trap2.val().Volume()
        expected_area2 = 0.5 * (6 + 10) * 12
        expected_vol2 = expected_area2 * extrude2
        print(f"[Step 2 - Trap2 raw] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Trap2 raw] Expected bbox: x=12, y=10, z=3")
        print(f"[Step 2 - Trap2 raw] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Trap2 raw] Faces: {trap2.faces().size()}")
        print(f"[Step 2 - Trap2 raw] {'PASS' if abs(bb2.xlen - 12) < 0.1 and abs(bb2.ylen - 10) < 0.1 and abs(bb2.zlen - 3) < 0.1 else 'MISMATCH: bbox wrong'}")
    
        # -----------------------------------------------------------------------
        # Step 3: Translate trap2 so its left edge aligns with the right face of trap1
        # trap1 right face is at x=10, so translate trap2 by x=10
        # Also center trap2 vertically relative to trap1 in Z:
        # trap1 z: 0 to 10, trap2 z: 0 to 3 → center trap2 at z=3.5 → translate z=3.5
        # -----------------------------------------------------------------------
        z_offset = (10 - extrude2) / 2.0  # center trap2 in Z relative to trap1
        trap2_translated = trap2.translate((10, 0, z_offset))
    
        # --- Debug: Step 3 ---
        bb2t = trap2_translated.val().BoundingBox()
        print(f"[Step 3 - Trap2 translated] BoundingBox: xmin={bb2t.xmin:.2f}, xmax={bb2t.xmax:.2f}")
        print(f"[Step 3 - Trap2 translated] ymin={bb2t.ymin:.2f}, ymax={bb2t.ymax:.2f}")
        print(f"[Step 3 - Trap2 translated] zmin={bb2t.zmin:.2f}, zmax={bb2t.zmax:.2f}")
        print(f"[Step 3 - Trap2 translated] Expected: x=10..22, y=0..10, z={z_offset:.2f}..{z_offset+extrude2:.2f}")
        print(f"[Step 3 - Trap2 translated] {'PASS' if abs(bb2t.xmin - 10) < 0.1 and abs(bb2t.xmax - 22) < 0.1 else 'MISMATCH: x range wrong'}")
    
        # -----------------------------------------------------------------------
        # Step 4: Union the two shapes
        # -----------------------------------------------------------------------
        result = trap1.union(trap2_translated)
    
        # --- Debug: Step 4 ---
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
        print(f"[Step 4 - Union] BoundingBox: x={bb_final.xlen:.2f}, y={bb_final.ylen:.2f}, z={bb_final.zlen:.2f}")
        print(f"[Step 4 - Union] xmin={bb_final.xmin:.2f}, xmax={bb_final.xmax:.2f}")
        print(f"[Step 4 - Union] ymin={bb_final.ymin:.2f}, ymax={bb_final.ymax:.2f}")
        print(f"[Step 4 - Union] zmin={bb_final.zmin:.2f}, zmax={bb_final.zmax:.2f}")
        print(f"[Step 4 - Union] Volume: {vol_final:.2f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        # Combined volume should be <= vol1 + vol2 (union may share some volume at interface)
        print(f"[Step 4 - Union] Vol1+Vol2={vol1+vol2:.2f}, Union vol={vol_final:.2f}")
        print(f"[Step 4 - Union] {'PASS' if vol_final <= vol1 + vol2 + 1.0 else 'MISMATCH: volume too large'}")
        print(f"[Step 4 - Union] X span {'PASS' if abs(bb_final.xmax - 22) < 0.1 else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # Final object verification
        # -----------------------------------------------------------------------
        TOL = 0.1
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xmin - 0) < TOL, f"xmin: expected 0, got {bb.xmin}"
        assert abs(bb.xmax - 22) < TOL, f"xmax: expected 22, got {bb.xmax}"
        assert abs(bb.ymin - 0) < TOL, f"ymin: expected 0, got {bb.ymin}"
        # ymax should be max of trap1 (y=8) and trap2 (y=10) → 10
        assert abs(bb.ymax - 10) < TOL, f"ymax: expected 10, got {bb.ymax}"
        # zmin should be 0
        assert abs(bb.zmin - 0) < TOL, f"zmin: expected 0, got {bb.zmin}"
        # zmax should be 10 (from trap1)
        assert abs(bb.zmax - 10) < TOL, f"zmax: expected 10, got {bb.zmax}"
    
        # Volume: union of two non-overlapping shapes = sum of volumes
        # They share only a line/edge at x=10, so volume = vol1 + vol2
        expected_vol_union = vol1 + vol2
        assert abs(result.val().Volume() - expected_vol_union) < 2.0, \
            f"Volume: expected ~{expected_vol_union:.2f}, got {result.val().Volume():.2f}"
    
        # Trap1 extrusion is 10mm, trap2 is 3mm — substantially less
        assert extrude2 < 10 * 0.5, f"Trap2 extrusion {extrude2} should be substantially less than trap1 (10)"
    
        # Trap2 is slightly larger: check area ratio
        area1 = 0.5 * (5 + 8) * 10
        area2 = 0.5 * (6 + 10) * 12
        assert area2 > area1, f"Trap2 area {area2} should be larger than trap1 area {area1}"
        assert area2 < area1 * 2.5, f"Trap2 area {area2} should be only slightly larger than trap1 area {area1}"
    
        # The result should have at least 2 solids worth of faces (complex union)
        assert result.faces().size() >= 6, f"Expected at least 6 faces, got {result.faces().size()}"
    
        # Check that trap2 is attached to the right side of trap1 (x=10 is shared boundary)
        assert bb.xmax > 10 + TOL, f"Result should extend beyond x=10 (trap2 attached to right)"
    
        print("[Final] All assertions passed!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00523882/gpt_generated.stl')
