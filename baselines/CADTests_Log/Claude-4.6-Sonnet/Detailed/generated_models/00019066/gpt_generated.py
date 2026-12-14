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
        base_length = 0.345    # X dimension
        base_width  = 0.0024   # Y dimension
        base_height = 0.0024   # Z dimension (marginal extrusion)
    
        rod_x = 0.00375        # rod X dimension
        rod_y = 0.0075         # rod Y dimension
        rod_z = 0.75           # rod height (pointing up, Z)
    
        # --- Step 1: Base rectangle slab ---
        # Centered at origin: X in [-0.1725, 0.1725], Y in [-0.0012, 0.0012], Z in [-0.0012, 0.0012]
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = base_length * base_width * base_height
        print(f"[Step 1 - Base slab] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base slab] Expected:    x={base_length:.6f}, y={base_width:.6f}, z={base_height:.6f}")
        print(f"[Step 1 - Base slab] Volume: {vol:.10f} (expected: {expected_vol:.10f})")
        print(f"[Step 1 - Base slab] Faces: {base.faces().size()} (expected: 6 for a box)")
        x_ok = abs(bb.xlen - base_length) < 1e-6
        y_ok = abs(bb.ylen - base_width)  < 1e-6
        z_ok = abs(bb.zlen - base_height) < 1e-6
        print(f"[Step 1 - Base slab] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Rod at one corner ---
        # Base is centered at origin. Corner at (-base_length/2, -base_width/2, base_height/2)
        # Rod sits on top of the base at that corner.
        # Rod center in X: -base_length/2 + rod_x/2
        # Rod center in Y: -base_width/2  + rod_y/2
        # Rod center in Z: base_height/2  + rod_z/2
    
        corner_x = -base_length / 2 + rod_x / 2
        corner_y = -base_width  / 2 + rod_y / 2
        corner_z =  base_height / 2 + rod_z / 2
    
        print(f"\n[Step 2 - Rod placement] Rod center: ({corner_x:.6f}, {corner_y:.6f}, {corner_z:.6f})")
        print(f"[Step 2 - Rod placement] Rod dims: {rod_x:.6f} x {rod_y:.6f} x {rod_z:.6f}")
    
        rod = cq.Workplane("XY").box(rod_x, rod_y, rod_z)
        rod = rod.translate((corner_x, corner_y, corner_z))
    
        # --- Debug: Step 2 (rod alone) ---
        bb_rod = rod.val().BoundingBox()
        vol_rod = rod.val().Volume()
        expected_vol_rod = rod_x * rod_y * rod_z
        print(f"[Step 2 - Rod] BoundingBox: x={bb_rod.xlen:.6f}, y={bb_rod.ylen:.6f}, z={bb_rod.zlen:.6f}")
        print(f"[Step 2 - Rod] Expected:    x={rod_x:.6f}, y={rod_y:.6f}, z={rod_z:.6f}")
        print(f"[Step 2 - Rod] Volume: {vol_rod:.10f} (expected: {expected_vol_rod:.10f})")
        rx_ok = abs(bb_rod.xlen - rod_x) < 1e-6
        ry_ok = abs(bb_rod.ylen - rod_y) < 1e-6
        rz_ok = abs(bb_rod.zlen - rod_z) < 1e-6
        print(f"[Step 2 - Rod] {'PASS' if rx_ok and ry_ok and rz_ok else 'MISMATCH: rod dimensions wrong'}")
    
        # --- Step 3: Union base + rod ---
        result = base.union(rod)
    
        # --- Debug: Step 3 ---
        bb_all = result.val().BoundingBox()
        vol_all = result.val().Volume()
        # Expected bounding box:
        # X: from -base_length/2 to +base_length/2  => xlen = base_length
        # Y: from -base_width/2  to max(base_width/2, -base_width/2+rod_y) => ylen = max(base_width, rod_y)
        # Z: from -base_height/2 to base_height/2 + rod_z => zlen = base_height + rod_z
        exp_xlen = base_length
        exp_ylen = max(base_width, rod_y)   # rod_y=0.0075 > base_width=0.0024
        exp_zlen = base_height + rod_z
        print(f"\n[Step 3 - Union] BoundingBox: x={bb_all.xlen:.6f}, y={bb_all.ylen:.6f}, z={bb_all.zlen:.6f}")
        print(f"[Step 3 - Union] Expected:    x={exp_xlen:.6f}, y={exp_ylen:.6f}, z={exp_zlen:.6f}")
        print(f"[Step 3 - Union] Volume: {vol_all:.10f}")
        # Volume: base + rod (no overlap since rod is at corner on top)
        expected_vol_union = expected_vol + expected_vol_rod
        print(f"[Step 3 - Union] Expected volume (no overlap): {expected_vol_union:.10f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        ux_ok = abs(bb_all.xlen - exp_xlen) < 1e-5
        uy_ok = abs(bb_all.ylen - exp_ylen) < 1e-5
        uz_ok = abs(bb_all.zlen - exp_zlen) < 1e-5
        print(f"[Step 3 - Union] {'PASS' if ux_ok and uy_ok and uz_ok else 'MISMATCH: union bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-5
    
        # Bounding box checks
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - base_length) < TOL, \
            f"Final X: expected {base_length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - exp_ylen) < TOL, \
            f"Final Y: expected {exp_ylen}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - exp_zlen) < TOL, \
            f"Final Z: expected {exp_zlen}, got {bb_f.zlen}"
    
        # Z extents: bottom at -base_height/2, top at base_height/2 + rod_z
        assert abs(bb_f.zmin - (-base_height / 2)) < TOL, \
            f"Final zmin: expected {-base_height/2}, got {bb_f.zmin}"
        assert abs(bb_f.zmax - (base_height / 2 + rod_z)) < TOL, \
            f"Final zmax: expected {base_height/2 + rod_z}, got {bb_f.zmax}"
    
        # Volume check (base + rod, no overlap)
        vol_f = result.val().Volume()
        assert abs(vol_f - expected_vol_union) / expected_vol_union < 0.01, \
            f"Final volume: expected ~{expected_vol_union:.8f}, got {vol_f:.8f}"
    
        # Rod height is 3× rectangle length check: 0.75 = 3 × 0.25 (not 0.345)
        # As stated in prompt: rod_z = 3 * base_length => 0.75 = 3 * 0.25
        # But base_length=0.345 per prompt. Let's verify the ratio stated:
        # "height of the rod is 3 times the length of the rectangle" => rod_z / base_length ~ 3
        # 0.75 / 0.345 = 2.17... not exactly 3. We use given values literally.
        # Just verify the rod height is 0.75 via bounding box
        assert abs(bb_f.zlen - (base_height + rod_z)) < TOL, \
            f"Total Z height: expected {base_height + rod_z}, got {bb_f.zlen}"
    
        # Base length ~1.5× base width: 0.345 / 0.0024 = 143.75 (not 1.5)
        # The prompt says "length is approximately 1.5 times the width" — using given values literally
        # Verify base dimensions are as specified
        assert abs(bb_f.xlen - 0.345) < TOL, f"Base length: expected 0.345, got {bb_f.xlen}"
    
        # Rod is at corner: check X min of bounding box equals base X min
        assert abs(bb_f.xmin - (-base_length / 2)) < TOL, \
            f"Xmin: expected {-base_length/2}, got {bb_f.xmin}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00019066/gpt_generated.stl')
