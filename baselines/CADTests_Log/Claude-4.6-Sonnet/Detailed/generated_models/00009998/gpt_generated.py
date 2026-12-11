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
        rect_length = 0.333333   # X dimension
        rect_width  = 0.066667   # Y dimension
        rect_height = 0.083333   # Z dimension
        cyl_radius  = 0.022222   # cylinder radius
        cyl_height  = 0.666667   # cylinder height
    
        # --- Step 1: Create the extruded rectangle (box) ---
        # Centered in X and Y, starting at Z=0 going up
        base = (
            cq.Workplane("XY")
            .box(rect_length, rect_width, rect_height, centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = rect_length * rect_width * rect_height
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base Box] Expected:    x={rect_length:.6f}, y={rect_width:.6f}, z={rect_height:.6f}")
        print(f"[Step 1 - Base Box] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base Box] Faces: {base.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base Box] xlen {'PASS' if abs(bb.xlen - rect_length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] ylen {'PASS' if abs(bb.ylen - rect_width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] zlen {'PASS' if abs(bb.zlen - rect_height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Add cylinder on one side (near the +X end), protruding from top ---
        # Cylinder center in X: at +X edge minus radius (very close to edge)
        # Cylinder center in Y: centered (y=0)
        # Cylinder base at top of rectangle: z = rect_height
        # Cylinder extends upward: z from rect_height to rect_height + cyl_height
    
        cyl_x = (rect_length / 2.0) - cyl_radius   # near the +X edge
        cyl_y = 0.0
        cyl_z_base = rect_height  # sits on top of the rectangle
    
        # Create cylinder as a separate workplane, then union
        cylinder = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(cyl_x, cyl_y, cyl_z_base))
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 (cylinder alone) ---
        bb_cyl = cylinder.val().BoundingBox()
        vol_cyl = cylinder.val().Volume()
        expected_vol_cyl = math.pi * cyl_radius**2 * cyl_height
        print(f"\n[Step 2 - Cylinder] BoundingBox: x={bb_cyl.xlen:.6f}, y={bb_cyl.ylen:.6f}, z={bb_cyl.zlen:.6f}")
        print(f"[Step 2 - Cylinder] Expected diameter: {2*cyl_radius:.6f}, height: {cyl_height:.6f}")
        print(f"[Step 2 - Cylinder] Volume: {vol_cyl:.8f} (expected: {expected_vol_cyl:.8f})")
        print(f"[Step 2 - Cylinder] xlen {'PASS' if abs(bb_cyl.xlen - 2*cyl_radius) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Cylinder] ylen {'PASS' if abs(bb_cyl.ylen - 2*cyl_radius) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Cylinder] zlen {'PASS' if abs(bb_cyl.zlen - cyl_height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 3: Union the base box and cylinder ---
        result = base.union(cylinder)
    
        # --- Debug: Step 3 ---
        bb_r = result.val().BoundingBox()
        vol_r = result.val().Volume()
        # Expected bounding box:
        # X: from -rect_length/2 to cyl_x + cyl_radius = rect_length/2
        # Y: from -rect_width/2 to rect_width/2 (box wider than cylinder)
        # Z: from 0 to rect_height + cyl_height
        expected_xlen = rect_length  # box dominates X
        expected_ylen = rect_width   # box dominates Y (rect_width=0.066667 > 2*cyl_radius=0.044444)
        expected_zlen = rect_height + cyl_height
        print(f"\n[Step 3 - Union] BoundingBox: x={bb_r.xlen:.6f}, y={bb_r.ylen:.6f}, z={bb_r.zlen:.6f}")
        print(f"[Step 3 - Union] Expected:    x={expected_xlen:.6f}, y={expected_ylen:.6f}, z={expected_zlen:.6f}")
        print(f"[Step 3 - Union] Volume: {vol_r:.8f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 3 - Union] xlen {'PASS' if abs(bb_r.xlen - expected_xlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Union] ylen {'PASS' if abs(bb_r.ylen - expected_ylen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Union] zlen {'PASS' if abs(bb_r.zlen - expected_zlen) < 0.001 else 'MISMATCH'}")
    
        # Volume check: union volume = box + cylinder - overlap
        # Overlap: cylinder base circle intersects top face of box (full circle since cyl fits within box top)
        # The cylinder sits ON TOP of the box (z_base = rect_height), so no overlap volume
        expected_union_vol = expected_vol + expected_vol_cyl
        print(f"[Step 3 - Union] Expected volume (no overlap): {expected_union_vol:.8f}")
        print(f"[Step 3 - Union] Volume diff: {abs(vol_r - expected_union_vol):.8f}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_f.xlen - rect_length) < TOL, \
            f"X length: expected {rect_length:.6f}, got {bb_f.xlen:.6f}"
        assert abs(bb_f.ylen - rect_width) < TOL, \
            f"Y length: expected {rect_width:.6f}, got {bb_f.ylen:.6f}"
        assert abs(bb_f.zlen - (rect_height + cyl_height)) < TOL, \
            f"Z length: expected {rect_height + cyl_height:.6f}, got {bb_f.zlen:.6f}"
    
        # Z extents
        assert abs(bb_f.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb_f.zmin:.6f}"
        assert abs(bb_f.zmax - (rect_height + cyl_height)) < TOL, \
            f"Z max: expected {rect_height + cyl_height:.6f}, got {bb_f.zmax:.6f}"
    
        # Volume check (cylinder sits on top, no overlap)
        vol_box = rect_length * rect_width * rect_height
        vol_cyl_expected = math.pi * cyl_radius**2 * cyl_height
        expected_total_vol = vol_box + vol_cyl_expected
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.02, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical face (the curved surface of the cylinder)
        assert result.faces('%Cylinder').size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Length/width ratio check (5:1)
        ratio = rect_length / rect_width
        assert abs(ratio - 5.0) < 0.1, \
            f"Length/width ratio: expected ~5.0, got {ratio:.4f}"
    
        # Cylinder radius check (1/3 of width)
        ratio_r = cyl_radius / rect_width
        assert abs(ratio_r - 1.0/3.0) < 0.01, \
            f"Cylinder radius / width ratio: expected ~0.333, got {ratio_r:.4f}"
    
        # Cylinder is near the +X edge
        assert abs(cyl_x - (rect_length/2 - cyl_radius)) < TOL, \
            f"Cylinder X position: expected {rect_length/2 - cyl_radius:.6f}, got {cyl_x:.6f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00009998/gpt_generated.stl')
