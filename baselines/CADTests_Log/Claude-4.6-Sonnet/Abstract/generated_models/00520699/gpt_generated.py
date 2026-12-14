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
        bulb_radius = 5.0       # radius of the thermometer bulb
        bulb_extrude = 3.0      # extrusion depth of the bulb
        stem_width = 4.0        # width of the stem rectangle
        stem_height = 40.0      # height (length) of the stem rectangle
        stem_extrude = 2.0      # extrusion depth of the stem (less than bulb)
    
        # The stem sits on top of the bulb circle.
        # Bulb circle center is at origin (0,0).
        # Top of bulb circle is at y = bulb_radius = 5.
        # Stem center Y = bulb_radius + stem_height/2
        stem_center_y = bulb_radius + stem_height / 2.0  # = 5 + 20 = 25
    
        # --- Step 1: Create the bulb (small circle extruded) ---
        bulb = (
            cq.Workplane("XY")
            .circle(bulb_radius)
            .extrude(bulb_extrude)
        )
    
        # --- Debug: Step 1 ---
        bb1 = bulb.val().BoundingBox()
        vol1 = bulb.val().Volume()
        expected_vol1 = math.pi * bulb_radius**2 * bulb_extrude
        print(f"[Step 1 - Bulb] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Bulb] Expected BBox: x={2*bulb_radius:.2f}, y={2*bulb_radius:.2f}, z={bulb_extrude:.2f}")
        print(f"[Step 1 - Bulb] Volume: {vol1:.4f}, Expected: {expected_vol1:.4f}")
        print(f"[Step 1 - Bulb] Faces: {bulb.faces().size()} (expected: 3 for cylinder)")
        print(f"[Step 1 - Bulb] {'PASS' if abs(bb1.xlen - 2*bulb_radius) < 0.01 and abs(bb1.ylen - 2*bulb_radius) < 0.01 and abs(bb1.zlen - bulb_extrude) < 0.01 else 'MISMATCH: bulb dimensions wrong'}")
    
        # --- Step 2: Create the stem (long rectangle extruded) ---
        # The stem is a separate box, then unioned with the bulb.
        # Stem: width=4, height=40, depth=2
        # Positioned so its bottom edge aligns with top of bulb (y=5)
        # Stem center: x=0, y=stem_center_y=25, z=stem_extrude/2=1
        stem = (
            cq.Workplane("XY")
            .center(0, stem_center_y)
            .rect(stem_width, stem_height)
            .extrude(stem_extrude)
        )
    
        # --- Debug: Step 2 ---
        bb2 = stem.val().BoundingBox()
        vol2 = stem.val().Volume()
        expected_vol2 = stem_width * stem_height * stem_extrude
        print(f"[Step 2 - Stem] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Stem] Expected BBox: x={stem_width:.2f}, y={stem_height:.2f}, z={stem_extrude:.2f}")
        print(f"[Step 2 - Stem] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Stem] Faces: {stem.faces().size()} (expected: 6 for box)")
        print(f"[Step 2 - Stem] Stem Y range: ymin={bb2.ymin:.2f} (expected ~{bulb_radius:.2f}), ymax={bb2.ymax:.2f} (expected ~{bulb_radius+stem_height:.2f})")
        print(f"[Step 2 - Stem] {'PASS' if abs(bb2.xlen - stem_width) < 0.01 and abs(bb2.ylen - stem_height) < 0.01 and abs(bb2.zlen - stem_extrude) < 0.01 else 'MISMATCH: stem dimensions wrong'}")
    
        # --- Step 3: Union bulb and stem ---
        result = bulb.union(stem)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # The union volume: bulb + stem - overlap region
        # Overlap: where stem (y=5..45, x=-2..2, z=0..2) overlaps bulb (circle r=5, z=0..3)
        # The stem bottom (y=5..45) only touches the bulb at y=5 (the very top edge of the circle)
        # At y=5, the circle has zero width (it's the top point), so overlap is negligible
        # Actually the stem starts at y=5 (top of circle), so there's minimal overlap
        # For a rough check: vol3 ≈ vol1 + vol2 (small overlap at the junction)
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] Expected BBox: x~{2*bulb_radius:.2f}, y~{bulb_radius+stem_height:.2f} (from -{bulb_radius} to +{bulb_radius+stem_height})")
        print(f"[Step 3 - Union] Volume: {vol3:.4f}")
        print(f"[Step 3 - Union] Expected approx volume: {vol1 + vol2:.4f} (bulb + stem, minimal overlap)")
        print(f"[Step 3 - Union] Y range: ymin={bb3.ymin:.2f} (expected ~{-bulb_radius:.2f}), ymax={bb3.ymax:.2f} (expected ~{bulb_radius+stem_height:.2f})")
        print(f"[Step 3 - Union] Z range: zmin={bb3.zmin:.2f} (expected 0), zmax={bb3.zmax:.2f} (expected {bulb_extrude:.2f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.ymin - (-bulb_radius)) < 0.1 and abs(bb3.ymax - (bulb_radius + stem_height)) < 0.1 else 'MISMATCH: union Y range wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        bb = result.val().BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - 2 * bulb_radius) < TOL, \
            f"X extent: expected {2*bulb_radius:.2f}, got {bb.xlen:.2f}"
        assert abs(bb.ymin - (-bulb_radius)) < TOL, \
            f"Y min: expected {-bulb_radius:.2f}, got {bb.ymin:.2f}"
        assert abs(bb.ymax - (bulb_radius + stem_height)) < TOL, \
            f"Y max: expected {bulb_radius + stem_height:.2f}, got {bb.ymax:.2f}"
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin:.2f}"
        assert abs(bb.zmax - bulb_extrude) < TOL, \
            f"Z max (bulb extrude): expected {bulb_extrude:.2f}, got {bb.zmax:.2f}"
    
        # Volume check: union volume should be between stem-only and bulb+stem
        vol = result.val().Volume()
        vol_min = max(vol1, vol2)
        vol_max = vol1 + vol2
        assert vol > vol_min, \
            f"Volume too small: {vol:.4f} should be > {vol_min:.4f}"
        assert vol <= vol_max + 0.01, \
            f"Volume too large: {vol:.4f} should be <= {vol_max:.4f}"
    
        # Cylindrical face check (bulb contributes at least 1 cylindrical face)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, \
            f"Expected at least 1 cylindrical face (bulb), got {cyl_faces}"
    
        # The stem top should be at y = bulb_radius + stem_height
        assert abs(bb.ymax - 45.0) < TOL, \
            f"Stem top Y: expected 45.0, got {bb.ymax:.2f}"
    
        # The bulb bottom should be at y = -bulb_radius
        assert abs(bb.ymin - (-5.0)) < TOL, \
            f"Bulb bottom Y: expected -5.0, got {bb.ymin:.2f}"
    
        # Check a point inside the bulb is inside the solid
        bulb_center_point = (0, 0, bulb_extrude / 2)
        assert result.val().isInside(bulb_center_point), \
            f"Point {bulb_center_point} should be inside the bulb"
    
        # Check a point inside the stem is inside the solid
        stem_mid_point = (0, stem_center_y, stem_extrude / 2)
        assert result.val().isInside(stem_mid_point), \
            f"Point {stem_mid_point} should be inside the stem"
    
        # Check a point outside is not inside
        outside_point = (0, -10, 1.5)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the solid"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520699/gpt_generated.stl')
