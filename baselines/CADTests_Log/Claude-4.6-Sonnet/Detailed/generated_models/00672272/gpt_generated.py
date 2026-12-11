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
        base_L = 0.647727   # length (X)
        base_W = 0.051136   # width (Y)
        base_H = 0.025568   # height (Z)
    
        sq_L = base_L / 16  # ≈ 0.040483 (length of small square in X)
        sq_W = base_W       # 0.051136 (width same as rectangle)
        sq_H = base_H / 3   # ≈ 0.008523 (height of small square)
    
        print(f"[Params] base: L={base_L}, W={base_W}, H={base_H}")
        print(f"[Params] square: L={sq_L:.6f}, W={sq_W:.6f}, H={sq_H:.6f}")
    
        # --- Step 1: Base rectangle box, centered at origin ---
        base = cq.Workplane("XY").box(base_L, base_W, base_H)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = base_L * base_W * base_H
        print(f"[Step 1 - Base] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base] Expected: x={base_L}, y={base_W}, z={base_H}")
        print(f"[Step 1 - Base] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb.xlen - base_L) < 1e-4 and abs(bb.ylen - base_W) < 1e-4 and abs(bb.zlen - base_H) < 1e-4 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Two small squares on top of the short edges ---
        # The squares are centered on the short edges of the base rectangle.
        # Short edges are at X = ±base_L/2, centered in Y.
        # The squares sit on top of the base (Z starts at base_H/2).
        # Center of each square in X: ±(base_L/2 - sq_L/2) so they are flush with the ends.
        # Actually "on the center of the shorter edges" = centered at the short face,
        # so square center X = ±base_L/2, half inside, half outside.
        # But more natural: squares are ON TOP of the base at the ends, fully within the base footprint.
        # Let's place them so their outer edge aligns with the base's short edge:
        # center_x = ±(base_L/2 - sq_L/2)
    
        center_x_pos = base_L / 2 - sq_L / 2   # positive end
        center_x_neg = -(base_L / 2 - sq_L / 2) # negative end
        center_z = base_H / 2 + sq_H / 2        # on top of base
    
        print(f"[Step 2] Square centers: x=±{center_x_pos:.6f}, z={center_z:.6f}")
    
        # Create positive-end square
        sq_pos = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(center_x_pos, 0, center_z))
            .box(sq_L, sq_W, sq_H)
        )
    
        # Create negative-end square
        sq_neg = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(center_x_neg, 0, center_z))
            .box(sq_L, sq_W, sq_H)
        )
    
        # --- Debug: Step 2 squares ---
        bb_pos = sq_pos.val().BoundingBox()
        bb_neg = sq_neg.val().BoundingBox()
        print(f"[Step 2 - sq_pos] BBox: x=[{bb_pos.xmin:.6f}, {bb_pos.xmax:.6f}], z=[{bb_pos.zmin:.6f}, {bb_pos.zmax:.6f}]")
        print(f"[Step 2 - sq_neg] BBox: x=[{bb_neg.xmin:.6f}, {bb_neg.xmax:.6f}], z=[{bb_neg.zmin:.6f}, {bb_neg.zmax:.6f}]")
        print(f"[Step 2 - sq_pos] dims: x={bb_pos.xlen:.6f}, y={bb_pos.ylen:.6f}, z={bb_pos.zlen:.6f}")
        print(f"[Step 2] Expected sq dims: x={sq_L:.6f}, y={sq_W:.6f}, z={sq_H:.6f}")
        print(f"[Step 2] {'PASS' if abs(bb_pos.xlen - sq_L) < 1e-5 and abs(bb_pos.ylen - sq_W) < 1e-5 and abs(bb_pos.zlen - sq_H) < 1e-5 else 'MISMATCH: square dims wrong'}")
    
        # --- Step 3: Union all parts ---
        result = base.union(sq_pos).union(sq_neg)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        base_vol = base_L * base_W * base_H
        sq_vol = sq_L * sq_W * sq_H
        # The squares sit on top of the base with no overlap (they are above the base)
        expected_total_vol = base_vol + 2 * sq_vol
        print(f"[Step 3 - Union] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Union] Expected BBox: x={base_L:.6f}, y={base_W:.6f}, z={base_H + sq_H:.6f}")
        print(f"[Step 3 - Union] Volume: {vol:.8f}, Expected: {expected_total_vol:.8f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb.xlen - base_L) < 1e-4 and abs(bb.ylen - base_W) < 1e-4 else 'MISMATCH: union bbox wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box: X = base_L, Y = base_W, Z = base_H + sq_H
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base_L) < TOL, f"X extent: expected {base_L}, got {bb.xlen}"
        assert abs(bb.ylen - base_W) < TOL, f"Y extent: expected {base_W}, got {bb.ylen}"
        expected_zlen = base_H + sq_H
        assert abs(bb.zlen - expected_zlen) < TOL, f"Z extent: expected {expected_zlen:.6f}, got {bb.zlen:.6f}"
    
        # Volume: base + 2 squares (no overlap since squares are on top)
        vol = result.val().Volume()
        expected_vol = base_L * base_W * base_H + 2 * sq_L * sq_W * sq_H
        assert abs(vol - expected_vol) / expected_vol < 0.01, f"Volume: expected {expected_vol:.8f}, got {vol:.8f}"
    
        # Symmetry: center of mass should be at X=0, Y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        # The object should have more than 6 faces (base box + protrusions)
        face_count = result.faces().size()
        assert face_count > 6, f"Face count: expected > 6, got {face_count}"
    
        print(f"\n[Final] All assertions PASSED")
        print(f"[Final] BBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"[Final] Volume: {vol:.8f}")
        print(f"[Final] Faces: {face_count}")
        print(f"[Final] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672272/gpt_generated.stl')
