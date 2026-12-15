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
        square_size = 20.0       # base square side length
        base_extrude = 5.0       # small extrusion for base along Y
        pillar_length = 20.0     # same length as square (X direction)
        pillar_width = 10.0      # half the square size (Z direction)
        pillar_extrude = 100.0   # large extrusion for pillar along Y
    
        # --- Step 1: Create base square on X-Z plane and extrude along Y ---
        # XZ plane: X is horizontal, Z is vertical, Y is the normal (extrusion direction)
        # A square of 20x20 on XZ plane, extruded 5 along Y
        base = (
            cq.Workplane("XZ")
            .rect(square_size, square_size)
            .extrude(base_extrude)
        )
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = square_size * square_size * base_extrude
        print(f"[Step 1 - Base slab] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base slab] ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}")
        print(f"[Step 1 - Base slab] Expected: x={square_size}, y={base_extrude}, z={square_size}")
        print(f"[Step 1 - Base slab] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base slab] Faces: {base.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base slab] {'PASS' if abs(bb.xlen - square_size) < 0.01 and abs(bb.ylen - base_extrude) < 0.01 and abs(bb.zlen - square_size) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create pillar rectangle on X-Z plane ---
        # Same length (20) in X, half width (10) in Z, centered at same location
        # Extrude large amount (100) along Y
        pillar = (
            cq.Workplane("XZ")
            .rect(pillar_length, pillar_width)
            .extrude(pillar_extrude)
        )
    
        # --- Debug: Step 2 ---
        bb2 = pillar.val().BoundingBox()
        vol2 = pillar.val().Volume()
        expected_vol2 = pillar_length * pillar_width * pillar_extrude
        print(f"[Step 2 - Pillar shaft] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Pillar shaft] ymin={bb2.ymin:.4f}, ymax={bb2.ymax:.4f}")
        print(f"[Step 2 - Pillar shaft] Expected: x={pillar_length}, y={pillar_extrude}, z={pillar_width}")
        print(f"[Step 2 - Pillar shaft] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Pillar shaft] Faces: {pillar.faces().size()} (expected: 6 for a box)")
        print(f"[Step 2 - Pillar shaft] {'PASS' if abs(bb2.xlen - pillar_length) < 0.01 and abs(bb2.ylen - pillar_extrude) < 0.01 and abs(bb2.zlen - pillar_width) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Union base slab and pillar shaft ---
        result = base.union(pillar)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # Overlap region: pillar (20x100x10) overlaps base (20x5x20) in the shared 20x5x10 region
        overlap_vol = pillar_length * base_extrude * pillar_width
        expected_union_vol = expected_vol + expected_vol2 - overlap_vol
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] ymin={bb3.ymin:.4f}, ymax={bb3.ymax:.4f}")
        print(f"[Step 3 - Union] Expected: x={square_size}, y={pillar_extrude}, z={square_size}")
        print(f"[Step 3 - Union] Volume: {vol3:.2f} (expected ~{expected_union_vol:.2f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        x_ok = abs(bb3.xlen - square_size) < 0.01
        y_ok = abs(bb3.ylen - pillar_extrude) < 0.01
        z_ok = abs(bb3.zlen - square_size) < 0.01
        print(f"[Step 3 - Union] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        bb_final = result.val().BoundingBox()
    
        # Bounding box length checks (use xlen/ylen/zlen, not min/max, to be direction-agnostic)
        assert abs(bb_final.xlen - square_size) < TOL, \
            f"X extent: expected {square_size}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - pillar_extrude) < TOL, \
            f"Y extent: expected {pillar_extrude}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - square_size) < TOL, \
            f"Z extent: expected {square_size}, got {bb_final.zlen:.4f}"
    
        # Volume check: union of base slab + pillar shaft minus overlap
        overlap_vol = pillar_length * base_extrude * pillar_width
        expected_vol_final = (square_size * square_size * base_extrude) + \
                             (pillar_length * pillar_width * pillar_extrude) - overlap_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {actual_vol:.2f}"
    
        # The base slab is wider than the pillar in Z: base spans full 20 in Z
        assert abs(bb_final.zlen - square_size) < TOL, \
            f"Z span should equal square_size={square_size}, got {bb_final.zlen:.4f}"
    
        # The pillar shaft is narrower in Z (half the square size)
        # Verify pillar_width < square_size
        assert pillar_width < square_size, \
            f"Pillar width {pillar_width} should be less than square size {square_size}"
    
        # The pillar extends much farther in Y than the base
        assert pillar_extrude > base_extrude * 10, \
            f"Pillar extrude {pillar_extrude} should be >> base extrude {base_extrude}"
    
        # Total Y span equals the pillar extrude (the larger of the two)
        assert abs(bb_final.ylen - pillar_extrude) < TOL, \
            f"Total Y span: expected {pillar_extrude}, got {bb_final.ylen:.4f}"
    
        # Should be a single solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Face count: union of two overlapping boxes produces 10 faces
        assert result.faces().size() == 10, \
            f"Expected 10 faces for T-shaped union, got {result.faces().size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00522404/gpt_generated.stl')
