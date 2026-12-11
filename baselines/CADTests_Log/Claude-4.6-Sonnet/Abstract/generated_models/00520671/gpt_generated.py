import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Base cylinder (large, slightly extruded) ---
        # Radius=20, height=5 — a wide flat disk
        base_cyl = cq.Workplane("XY").cylinder(height=5, radius=20)
    
        # --- Debug: Step 1 ---
        bb = base_cyl.val().BoundingBox()
        vol = base_cyl.val().Volume()
        expected_vol = math.pi * 20**2 * 5
        face_count = base_cyl.faces().size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected bbox: 40 x 40 x 5")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Base Cylinder] {'PASS' if abs(bb.xlen - 40) < 0.1 and abs(bb.ylen - 40) < 0.1 and abs(bb.zlen - 5) < 0.1 else 'MISMATCH: base cylinder dimensions wrong'}")
        print(f"[Step 1 - Base Cylinder] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Inner cylinder (smaller, taller) in the center of the base ---
        # Radius=8, height=20, placed at center (0,0) on top of base cylinder top face
        # We union it with the base cylinder
        inner_cyl = cq.Workplane("XY").cylinder(height=20, radius=8)
    
        # Union the inner cylinder with the base
        result = base_cyl.union(inner_cyl)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        # Volume = base cylinder + inner cylinder above base (inner cylinder overlaps base by 2.5mm on each side)
        # base: pi*20^2*5, inner: pi*8^2*20, overlap: pi*8^2*5
        vol_base = math.pi * 20**2 * 5
        vol_inner = math.pi * 8**2 * 20
        vol_overlap = math.pi * 8**2 * 5
        expected_vol2 = vol_base + vol_inner - vol_overlap
        face_count2 = result.faces().size()
        print(f"[Step 2 - Union with Inner Cylinder] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Union with Inner Cylinder] Expected bbox: 40 x 40 x 10 (base z=-2.5..2.5, inner z=-10..10)")
        print(f"[Step 2 - Union with Inner Cylinder] Volume: {vol2:.2f}, Expected ~{expected_vol2:.2f}")
        print(f"[Step 2 - Union with Inner Cylinder] Face count: {face_count2}")
        print(f"[Step 2 - Union with Inner Cylinder] BBox Z {'PASS' if abs(bb2.zlen - 20) < 0.5 else 'MISMATCH: z height wrong'}")
        print(f"[Step 2 - Union with Inner Cylinder] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.05 else 'MISMATCH'}")
    
        # --- Step 3: Cut a small rectangle on the right side of the inner cylinder ---
        # The inner cylinder has radius=8, centered at x=0, y=0
        # "Right side" means +X direction
        # Cut box: width=6 (x), depth=4 (y), height=25 (z, full height to cut through)
        # Position: centered at x = 8 (right edge of inner cylinder), y=0
        # Box from x=5 to x=13, y=-2 to y=2, z=-12.5 to z=12.5
        cut_box = cq.Workplane("XY").box(8, 4, 25, centered=True).translate((9, 0, 0))
    
        result = result.cut(cut_box)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        face_count3 = result.faces().size()
        # Volume after cut: previous volume minus the intersection of cut_box with the solid
        # The cut box (x: 5..13, y:-2..2, z:-12.5..12.5) intersects:
        #   - inner cylinder (r=8): partial intersection on right side
        #   - base cylinder (r=20): partial intersection
        print(f"[Step 3 - Rectangle Cut] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Rectangle Cut] Volume: {vol3:.2f} (should be less than {vol2:.2f})")
        print(f"[Step 3 - Rectangle Cut] Face count: {face_count3}")
        print(f"[Step 3 - Rectangle Cut] Volume reduced: {'PASS' if vol3 < vol2 else 'MISMATCH: volume should decrease after cut'}")
        # The bounding box x should still be ~40 (base cylinder dominates)
        print(f"[Step 3 - Rectangle Cut] BBox x ~40: {'PASS' if abs(bb3.xlen - 40) < 1.0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box: base cylinder dominates x and y (40x40), z from inner cylinder (-10 to 10 = 20)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - 40) < TOL, f"Final X bbox: expected ~40, got {bb_final.xlen:.3f}"
        assert abs(bb_final.ylen - 40) < TOL, f"Final Y bbox: expected ~40, got {bb_final.ylen:.3f}"
        assert abs(bb_final.zlen - 20) < TOL, f"Final Z bbox: expected ~20, got {bb_final.zlen:.3f}"
    
        # Volume should be less than the uncut union volume
        assert result.val().Volume() < vol2, \
            f"Volume after cut ({result.val().Volume():.2f}) should be less than before cut ({vol2:.2f})"
    
        # Volume should be positive and substantial
        assert result.val().Volume() > 0, "Volume must be positive"
        assert result.val().Volume() > vol2 * 0.5, \
            f"Volume after cut ({result.val().Volume():.2f}) should be > 50% of pre-cut volume ({vol2:.2f})"
    
        # Should have cylindrical faces (from both cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces, got {cyl_faces}"
        print(f"[Final] Cylindrical faces: {cyl_faces}")
    
        # Should have planar faces (top/bottom of cylinders + rectangle cut walls)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 4, f"Expected at least 4 planar faces, got {planar_faces}"
        print(f"[Final] Planar faces: {planar_faces}")
    
        # The solid should contain the center point (0,0,0)
        center_inside = result.val().isInside((0, 0, 0))
        assert center_inside, "Center point (0,0,0) should be inside the solid"
        print(f"[Final] Center (0,0,0) inside solid: {center_inside}")
    
        # The right side cut: point at (9, 0, 0) should be OUTSIDE (cut removed it)
        right_cut_outside = not result.val().isInside((9, 0, 0))
        assert right_cut_outside, "Point (9, 0, 0) should be outside (cut region)"
        print(f"[Final] Point (9,0,0) outside (cut region): {right_cut_outside}")
    
        # The left side of inner cylinder should still be inside
        left_inside = result.val().isInside((-5, 0, 0))
        assert left_inside, "Point (-5, 0, 0) should be inside the inner cylinder"
        print(f"[Final] Point (-5,0,0) inside inner cylinder: {left_inside}")
    
        print(f"\n[Final Summary] Volume: {result.val().Volume():.2f}")
        print(f"[Final Summary] BBox: {bb_final.xlen:.2f} x {bb_final.ylen:.2f} x {bb_final.zlen:.2f}")
        print(f"[Final Summary] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520671/gpt_generated.stl')
