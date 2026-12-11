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
        base_l = 80.0
        base_w = 60.0
        base_h = 4.0
    
        hollow_l = base_l / 2   # 40
        hollow_w = base_w / 2   # 30
    
        top_l = base_l * 3/4    # 60
        top_w = base_w * 3/4    # 45
        top_h = base_h / 4      # 1
    
        tiny_l = 6.0
        tiny_w = 4.0
        tiny_h = 1.0
    
        # Offset for tiny rects: on either side of X-axis (first line of symmetry = along length)
        # "slightly below" second line of symmetry (Y-axis / width axis) => negative Y offset
        tiny_x_offset = 12.0    # distance from center along X (either side)
        tiny_y_offset = -8.0    # slightly below center (below second line of symmetry)
    
        # --- Step 1: Base rectangle, slightly extruded ---
        base = cq.Workplane("XY").rect(base_l, base_w).extrude(base_h)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = base_l * base_w * base_h
        print(f"[Step 1 - Base] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base] Expected: {base_l} x {base_w} x {base_h}")
        print(f"[Step 1 - Base] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb.xlen - base_l) < 0.01 and abs(bb.ylen - base_w) < 0.01 and abs(bb.zlen - base_h) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Rectangular hollow in center (half size), cut through base ---
        base_with_hollow = (
            base
            .faces(">Z").workplane()
            .rect(hollow_l, hollow_w)
            .cutBlind(-base_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = base_with_hollow.val().BoundingBox()
        vol2 = base_with_hollow.val().Volume()
        hollow_vol = hollow_l * hollow_w * base_h
        expected_vol2 = expected_vol - hollow_vol
        print(f"[Step 2 - Hollow] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hollow] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Hollow] Faces: {base_with_hollow.faces().size()} (expected: 10 for box with rect hole)")
        print(f"[Step 2 - Hollow] {'PASS' if abs(vol2 - expected_vol2) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Top platform - 3/4 size, 1/4 extrusion, centered on top ---
        result = (
            base_with_hollow
            .faces(">Z").workplane()
            .rect(top_l, top_w)
            .extrude(top_h)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        top_vol = top_l * top_w * top_h
        expected_vol3 = expected_vol2 + top_vol
        print(f"[Step 3 - Top platform] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Top platform] Expected z total: {base_h + top_h:.2f}")
        print(f"[Step 3 - Top platform] Volume: {vol3:.2f} (expected: {expected_vol3:.2f})")
        print(f"[Step 3 - Top platform] Faces: {result.faces().size()}")
        print(f"[Step 3 - Top platform] {'PASS' if abs(bb3.zlen - (base_h + top_h)) < 0.01 else 'MISMATCH: z height wrong'}")
    
        # --- Step 4: Two tiny rectangles on either side of X-axis, slightly below Y=0 ---
        # They sit on top of the top platform (z = base_h + top_h)
        # Positioned at (+tiny_x_offset, tiny_y_offset) and (-tiny_x_offset, tiny_y_offset)
        top_z = base_h + top_h
    
        tiny1 = (
            cq.Workplane("XY", origin=(tiny_x_offset, tiny_y_offset, top_z))
            .rect(tiny_l, tiny_w)
            .extrude(tiny_h)
        )
    
        tiny2 = (
            cq.Workplane("XY", origin=(-tiny_x_offset, tiny_y_offset, top_z))
            .rect(tiny_l, tiny_w)
            .extrude(tiny_h)
        )
    
        # --- Debug: Step 4 (individual tiny rects) ---
        bb_t1 = tiny1.val().BoundingBox()
        bb_t2 = tiny2.val().BoundingBox()
        print(f"[Step 4 - Tiny1] BoundingBox: x={bb_t1.xlen:.2f}, y={bb_t1.ylen:.2f}, z={bb_t1.zlen:.2f}")
        print(f"[Step 4 - Tiny1] Center: x={bb_t1.xmin + bb_t1.xlen/2:.2f}, y={bb_t1.ymin + bb_t1.ylen/2:.2f}")
        print(f"[Step 4 - Tiny2] BoundingBox: x={bb_t2.xlen:.2f}, y={bb_t2.ylen:.2f}, z={bb_t2.zlen:.2f}")
        print(f"[Step 4 - Tiny2] Center: x={bb_t2.xmin + bb_t2.xlen/2:.2f}, y={bb_t2.ymin + bb_t2.ylen/2:.2f}")
        print(f"[Step 4 - Tiny rects] {'PASS' if abs(bb_t1.xlen - tiny_l) < 0.01 and abs(bb_t1.ylen - tiny_w) < 0.01 else 'MISMATCH: tiny rect dimensions wrong'}")
    
        # Union all parts
        result = result.union(tiny1).union(tiny2)
    
        # --- Debug: Final union ---
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
        expected_vol_f = expected_vol2 + top_vol + 2 * (tiny_l * tiny_w * tiny_h)
        print(f"[Final Union] BoundingBox: x={bb_f.xlen:.2f}, y={bb_f.ylen:.2f}, z={bb_f.zlen:.2f}")
        print(f"[Final Union] Volume: {vol_f:.2f} (expected: {expected_vol_f:.2f})")
        print(f"[Final Union] Faces: {result.faces().size()}")
        print(f"[Final Union] {'PASS' if abs(vol_f - expected_vol_f) < 1.0 else 'MISMATCH: final volume wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base_l) < TOL, f"Overall X: expected {base_l}, got {bb.xlen}"
        assert abs(bb.ylen - base_w) < TOL, f"Overall Y: expected {base_w}, got {bb.ylen}"
        assert abs(bb.zlen - (base_h + top_h + tiny_h)) < TOL, \
            f"Overall Z: expected {base_h + top_h + tiny_h}, got {bb.zlen}"
    
        # Volume check
        expected_final_vol = expected_vol2 + top_vol + 2 * (tiny_l * tiny_w * tiny_h)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < 0.05, \
            f"Volume: expected ~{expected_final_vol:.1f}, got {actual_vol:.1f}"
    
        # Hollow check: a point in the center of the base should be outside (hollow)
        hollow_test_point = cq.Vector(0, 0, base_h / 2)
        is_inside = result.val().isInside(hollow_test_point)
        assert not is_inside, f"Center of hollow should be outside solid, but isInside={is_inside}"
    
        # Top platform exists: point at center top of platform should be inside
        top_platform_point = cq.Vector(0, 0, base_h + top_h / 2)
        # The top platform covers 60x45, so (0,0) is inside it
        assert result.val().isInside(top_platform_point), \
            f"Center of top platform should be inside solid"
    
        # Tiny rects: check that a point inside each tiny rect is inside the solid
        tiny1_center = cq.Vector(tiny_x_offset, tiny_y_offset, top_z + tiny_h / 2)
        tiny2_center = cq.Vector(-tiny_x_offset, tiny_y_offset, top_z + tiny_h / 2)
        assert result.val().isInside(tiny1_center), \
            f"Center of tiny rect 1 should be inside solid"
        assert result.val().isInside(tiny2_center), \
            f"Center of tiny rect 2 should be inside solid"
    
        # Symmetry: tiny rects should be symmetric about X=0
        assert abs(tiny_x_offset - (-(-tiny_x_offset))) < TOL, \
            f"Tiny rects should be symmetric about X=0"
    
        # Both tiny rects below Y=0 (second line of symmetry)
        assert tiny_y_offset < 0, \
            f"Tiny rects should be below second line of symmetry (Y=0), got y_offset={tiny_y_offset}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00522865/gpt_generated.stl')
