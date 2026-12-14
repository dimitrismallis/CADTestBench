import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length  = 0.333015   # X dimension
        width   = 0.908225   # Y dimension
        height  = 0.006055   # Z dimension
        cut_sz  = 0.090822   # cutout square side
    
        # Half-extents of main rectangle
        hx = length / 2   # 0.1665075
        hy = width  / 2   # 0.4541125
    
        # Cutout centers: positioned so outer edges align with rectangle corners
        # Each cutout center is inset from the corner by half the cutout size
        cx_off = hx - cut_sz / 2   # 0.1665075 - 0.045411 = 0.121096
        cy_off = hy - cut_sz / 2   # 0.4541125 - 0.045411 = 0.408701
    
        # --- Step 1: Base rectangle ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol_base = length * width * height
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected:    x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 1 - Base box] Volume: {result.val().Volume():.8f} (expected: {vol_base:.8f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - length) < 1e-5 and abs(bb.ylen - width) < 1e-5 and abs(bb.zlen - height) < 1e-5 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Corner cutouts using explicit box subtraction ---
        # Build each corner cutout as a separate box and subtract it
        # Corner centers (cx, cy) with cutout centered there
        corner_centers = [
            ( cx_off,  cy_off),   # top-right
            (-cx_off,  cy_off),   # top-left
            (-cx_off, -cy_off),   # bottom-left
            ( cx_off, -cy_off),   # bottom-right
        ]
    
        for (cx, cy) in corner_centers:
            # Create a cutter box centered at (cx, cy, 0) with full height
            cutter = (
                cq.Workplane("XY")
                .box(cut_sz, cut_sz, height)
                .translate((cx, cy, 0))
            )
            result = result.cut(cutter)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol_cut_total = 4 * cut_sz * cut_sz * height
        vol_expected = vol_base - vol_cut_total
        actual_vol = result.val().Volume()
        print(f"\n[Step 2 - Cutouts] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cutouts] Expected BB: x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 2 - Cutouts] Volume: {actual_vol:.8f}")
        print(f"[Step 2 - Cutouts] Expected volume: {vol_expected:.8f} (base - 4 cutouts)")
        print(f"[Step 2 - Cutouts] Volume diff: {abs(actual_vol - vol_expected):.2e}")
        print(f"[Step 2 - Cutouts] Faces: {result.faces().size()}")
        print(f"[Step 2 - Cutouts] BB x match: {'PASS' if abs(bb2.xlen - length) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Cutouts] BB y match: {'PASS' if abs(bb2.ylen - width)  < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Cutouts] BB z match: {'PASS' if abs(bb2.zlen - height) < 1e-5 else 'MISMATCH'}")
        vol_match = abs(actual_vol - vol_expected) / vol_expected < 0.01
        print(f"[Step 2 - Cutouts] Volume match: {'PASS' if vol_match else 'MISMATCH'}")
    
        # --- Debug: Point containment tests ---
        solid = result.val()
        # Center of body should be inside
        test_inside_body = solid.isInside((0.0, 0.0, 0.0))
        # Center of each corner cutout should NOT be inside
        test_cut_results = []
        for (cx, cy) in corner_centers:
            inside = solid.isInside((cx, cy, 0.0))
            test_cut_results.append(inside)
    
        print(f"\n[Step 2 - Point tests]")
        print(f"  Center of body (0,0,0) inside solid: {test_inside_body} (expected: True)")
        for i, ((cx, cy), inside) in enumerate(zip(corner_centers, test_cut_results)):
            print(f"  Corner cutout {i} ({cx:.4f},{cy:.4f},0) inside solid: {inside} (expected: False)")
        print(f"  Body center: {'PASS' if test_inside_body else 'MISMATCH'}")
        print(f"  All cutouts outside: {'PASS' if not any(test_cut_results) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        bb_f = result.val().BoundingBox()
    
        # Bounding box should still match the original rectangle
        assert abs(bb_f.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_f.zlen}"
    
        # Volume: base minus 4 corner cutouts
        vol_exp = vol_base - vol_cut_total
        actual_vol_f = result.val().Volume()
        assert abs(actual_vol_f - vol_exp) / vol_exp < 0.01, \
            f"Volume: expected ~{vol_exp:.8f}, got {actual_vol_f:.8f}"
    
        # The solid should contain the body center
        assert result.val().isInside((0.0, 0.0, 0.0)), \
            "Body center (0,0,0) should be inside the solid"
    
        # The solid should NOT contain the center of any corner cutout
        for (cx, cy) in corner_centers:
            assert not result.val().isInside((cx, cy, 0.0)), \
                f"Corner cutout center ({cx:.4f},{cy:.4f},0) should NOT be inside the solid"
    
        # There should be exactly 1 solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Bounding box center should be near origin (symmetric)
        cx_bb = (bb_f.xmin + bb_f.xmax) / 2
        cy_bb = (bb_f.ymin + bb_f.ymax) / 2
        cz_bb = (bb_f.zmin + bb_f.zmax) / 2
        assert abs(cx_bb) < TOL, f"Bounding box not centered in X: center={cx_bb}"
        assert abs(cy_bb) < TOL, f"Bounding box not centered in Y: center={cy_bb}"
        assert abs(cz_bb) < TOL, f"Bounding box not centered in Z: center={cz_bb}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670274/gpt_generated.stl')
