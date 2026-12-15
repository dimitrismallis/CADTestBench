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
        base_size = 50.0      # base square side length
        base_height = 20.0    # extrusion height along Z
        small_size = base_size / 5.0  # 10.0 — 1/5th of base
    
        # Top-right corner of base square (centered at origin): (25, 25)
        # Small square top-right corner must touch (25, 25)
        # Small square center = (25 - small_size/2, 25 - small_size/2) = (20, 20)
        small_cx = (base_size / 2) - (small_size / 2)   # 20.0
        small_cy = (base_size / 2) - (small_size / 2)   # 20.0
    
        # --- Step 1: Base square extruded along Z ---
        result = cq.Workplane("XY").rect(base_size, base_size).extrude(base_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_size * base_size * base_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base extrude] Expected: {base_size} x {base_size} x {base_height}")
        print(f"[Step 1 - Base extrude] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base extrude] Faces: {face_count} (expected 6 for a box)")
        print(f"[Step 1 - Base extrude] BBox PASS" if (
            abs(bb.xlen - base_size) < 0.01 and
            abs(bb.ylen - base_size) < 0.01 and
            abs(bb.zlen - base_height) < 0.01
        ) else "[Step 1 - Base extrude] BBox MISMATCH")
        print(f"[Step 1 - Base extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        # --- Step 2: Negative extrude of small square at top-right corner ---
        # Work on the top face (>Z), place workplane there
        # Draw the small square centered at (small_cx, small_cy) = (20, 20)
        # Then cut downward through the full height
        result = (
            result
            .faces(">Z").workplane()
            .center(small_cx, small_cy)
            .rect(small_size, small_size)
            .cutBlind(-base_height)   # cut downward (negative = into solid)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cut_vol = small_size * small_size * base_height
        expected_vol2 = expected_vol - cut_vol
        face_count2 = result.faces().size()
        print(f"\n[Step 2 - Cut small square] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cut small square] Expected BBox: {base_size} x {base_size} x {base_height}")
        print(f"[Step 2 - Cut small square] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Cut small square] Cut volume removed: {cut_vol:.4f}")
        print(f"[Step 2 - Cut small square] Faces: {face_count2}")
        print(f"[Step 2 - Cut small square] BBox {'PASS' if abs(bb2.xlen - base_size) < 0.01 and abs(bb2.ylen - base_size) < 0.01 and abs(bb2.zlen - base_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Cut small square] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.5 else 'MISMATCH'}")
    
        # --- Debug: Verify corner geometry ---
        # The top-right corner of the base is at (25, 25, 20)
        # The cut removes material from (15,15,0) to (25,25,20)
        # Check that the point (24, 24, 10) is NOT inside the solid (it's in the cut region)
        # Check that the point (0, 0, 10) IS inside the solid (center of base)
        solid = result.val()
        inside_center = solid.isInside((0, 0, 10))
        inside_cut = solid.isInside((22, 22, 10))   # inside the cut region
        inside_base_corner = solid.isInside((-20, -20, 10))  # opposite corner, should be inside
        print(f"[Step 2 - Cut small square] Center (0,0,10) inside solid: {inside_center} (expected True)")
        print(f"[Step 2 - Cut small square] Cut region (22,22,10) inside solid: {inside_cut} (expected False)")
        print(f"[Step 2 - Cut small square] Opposite corner (-20,-20,10) inside solid: {inside_base_corner} (expected True)")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_REL = 0.001  # 0.1% relative tolerance
    
        # Bounding box should still be the full base size (cut is at corner, doesn't reduce bbox)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - base_size) < TOL, \
            f"Final X bbox: expected {base_size}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - base_size) < TOL, \
            f"Final Y bbox: expected {base_size}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - base_height) < TOL, \
            f"Final Z bbox: expected {base_height}, got {bb_final.zlen}"
    
        # Volume: base minus the cut chunk
        final_vol = result.val().Volume()
        expected_final_vol = (base_size * base_size * base_height) - (small_size * small_size * base_height)
        assert abs(final_vol - expected_final_vol) / expected_final_vol < VOL_TOL_REL, \
            f"Final volume: expected {expected_final_vol:.4f}, got {final_vol:.4f}"
    
        # The cut region should NOT be inside the solid
        assert not result.val().isInside((22, 22, 10)), \
            "Point (22,22,10) should be outside solid (in cut region)"
        assert not result.val().isInside((24, 24, 5)), \
            "Point (24,24,5) should be outside solid (in cut region)"
    
        # The center and opposite corner should be inside
        assert result.val().isInside((0, 0, 10)), \
            "Point (0,0,10) should be inside solid (center)"
        assert result.val().isInside((-20, -20, 10)), \
            "Point (-20,-20,10) should be inside solid (opposite corner region)"
    
        # Face count: a box has 6 faces; cutting a corner notch adds faces
        # The cut creates: 1 bottom face of notch + 2 side walls of notch (the other 2 sides are flush with base edges)
        # Actually: base has 6 faces; cut removes top-right corner area from top face (splits it)
        # and adds 3 new faces (bottom of cut + 2 inner walls), top face gets a hole cut out
        # Expected faces: 6 (base) - 1 (top face replaced) + 1 (top face with notch) + 3 (notch walls + bottom) = 9
        # But since the cut is at the corner (two sides flush with base), only 1 inner wall + 1 bottom added
        # Let's just check it's more than 6
        face_count_final = result.faces().size()
        assert face_count_final > 6, \
            f"Face count should be > 6 after corner cut, got {face_count_final}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] BBox: {bb_final.xlen:.2f} x {bb_final.ylen:.2f} x {bb_final.zlen:.2f}")
        print(f"[Final Verification] Volume: {final_vol:.4f} (expected {expected_final_vol:.4f})")
        print(f"[Final Verification] Faces: {face_count_final}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520976/gpt_generated.stl')
