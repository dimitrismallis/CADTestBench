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
        length = 0.475652
        width_base = 0.198188   # wider bottom rectangle
        width_top  = 0.049547   # narrower top rectangle
        height     = 0.317101   # extrusion height for each tier
    
        # --- Step 1: Create the base (wider) rectangle, centered at origin ---
        # Box centered at origin: spans X: [-length/2, length/2], Y: [-width_base/2, width_base/2], Z: [0, height]
        # Use centered=(True, True, False) so it sits on XY plane and grows upward
        base = cq.Workplane("XY").box(length, width_base, height, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = length * width_base * height
        print(f"[Step 1 - Base rect] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base rect] Expected:    x={length:.6f}, y={width_base:.6f}, z={height:.6f}")
        print(f"[Step 1 - Base rect] Volume: {vol1:.8f} (expected: {expected_vol1:.8f})")
        print(f"[Step 1 - Base rect] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb1.xlen - length) < 1e-4 and abs(bb1.ylen - width_base) < 1e-4 and abs(bb1.zlen - height) < 1e-4 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the top (narrower) rectangle, centered at same XY, placed on top ---
        # The top tier sits at Z = height to Z = 2*height
        # Centered in X and Y at origin, offset in Z by height
        top = (
            cq.Workplane("XY")
            .workplane(offset=height)
            .box(length, width_top, height, centered=(True, True, False))
        )
    
        # --- Debug: Step 2 ---
        bb2 = top.val().BoundingBox()
        vol2 = top.val().Volume()
        expected_vol2 = length * width_top * height
        print(f"[Step 2 - Top rect]  BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Top rect]  Expected:    x={length:.6f}, y={width_top:.6f}, z={height:.6f}")
        print(f"[Step 2 - Top rect]  Z range: zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        print(f"[Step 2 - Top rect]  Expected Z:  zmin={height:.6f}, zmax={2*height:.6f}")
        print(f"[Step 2 - Top rect]  Volume: {vol2:.8f} (expected: {expected_vol2:.8f})")
        print(f"[Step 2 - Top rect]  Faces: {top.faces().size()} (expected: 6)")
        print(f"[Step 2 - Top rect]  {'PASS' if abs(bb2.xlen - length) < 1e-4 and abs(bb2.ylen - width_top) < 1e-4 and abs(bb2.zlen - height) < 1e-4 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 2 - Top rect]  Z placement: {'PASS' if abs(bb2.zmin - height) < 1e-4 and abs(bb2.zmax - 2*height) < 1e-4 else 'MISMATCH: Z placement wrong'}")
    
        # --- Step 3: Union the two tiers ---
        result = base.union(top)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2  # no overlap since they are stacked
        total_height = 2 * height
        print(f"[Step 3 - Union]     BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Union]     Expected:    x={length:.6f}, y={width_base:.6f}, z={total_height:.6f}")
        print(f"[Step 3 - Union]     Z range: zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f}")
        print(f"[Step 3 - Union]     Volume: {vol3:.8f} (expected: {expected_vol3:.8f})")
        face_count = result.faces().size()
        print(f"[Step 3 - Union]     Faces: {face_count}")
        print(f"[Step 3 - Union]     {'PASS' if abs(bb3.xlen - length) < 1e-4 and abs(bb3.ylen - width_base) < 1e-4 and abs(bb3.zlen - total_height) < 1e-4 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 3 - Union]     Volume check: {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.01 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width_base) < TOL, f"Y length: expected {width_base} (base width), got {bb.ylen}"
        assert abs(bb.zlen - 2 * height) < TOL, f"Z length: expected {2*height}, got {bb.zlen}"
    
        # Z extents: starts at 0, ends at 2*height
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - 2 * height) < TOL, f"Z max: expected {2*height}, got {bb.zmax}"
    
        # Volume: sum of both tiers (no overlap)
        expected_total_vol = length * width_base * height + length * width_top * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected {expected_total_vol:.8f}, got {actual_vol:.8f}"
    
        # The top tier is narrower: check that a point in the base tier but outside top tier is inside the solid
        # Base tier: Y spans [-width_base/2, width_base/2], top tier: Y spans [-width_top/2, width_top/2]
        # A point at Y = width_base/2 * 0.9 (outside top tier) at Z = height/2 (in base tier) should be inside
        y_outside_top = width_base / 2 * 0.9
        z_in_base = height / 2
        point_in_base_only = cq.Vector(0, y_outside_top, z_in_base)
        assert result.val().isInside(point_in_base_only), \
            f"Point {point_in_base_only} should be inside base tier but is not"
    
        # A point at Y = width_base/2 * 0.9 at Z = height * 1.5 (in top tier) should be OUTSIDE
        z_in_top = height * 1.5
        point_outside_top = cq.Vector(0, y_outside_top, z_in_top)
        assert not result.val().isInside(point_outside_top), \
            f"Point {point_outside_top} should be outside top tier but is inside"
    
        # A point at Y = 0 (center) at Z = height * 1.5 (in top tier) should be inside
        point_in_top = cq.Vector(0, 0, z_in_top)
        assert result.val().isInside(point_in_top), \
            f"Point {point_in_top} should be inside top tier but is not"
    
        # Face count: tiered shape should have more than 6 faces
        assert result.faces().size() > 6, \
            f"Face count: expected > 6 for tiered shape, got {result.faces().size()}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00984833/gpt_generated.stl')
