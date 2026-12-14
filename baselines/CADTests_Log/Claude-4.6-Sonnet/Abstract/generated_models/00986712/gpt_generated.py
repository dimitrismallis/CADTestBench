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
        length = 80.0   # long dimension (X)
        width  = 30.0   # short dimension (Y)
        height = 10.0   # extrusion height (Z)
        fillet_r = 6.0  # corner fillet radius
        hole_d   = 5.0  # hole diameter
        hole_r   = hole_d / 2.0
        # Holes near the rounded corners (top long edge, y ~ +width/2)
        hole_offset_x = length / 2 - fillet_r - hole_r - 3.0   # ~28.5 from center
        hole_offset_y = width / 2 - fillet_r - hole_r - 2.0    # ~4.5 from center
    
        print(f"[Params] length={length}, width={width}, height={height}")
        print(f"[Params] fillet_r={fillet_r}, hole_d={hole_d}")
        print(f"[Params] hole positions: (±{hole_offset_x:.2f}, {hole_offset_y:.2f})")
    
        # --- Step 1: Create sketch with rectangle and fillet two corners on same long edge ---
        sketch = (
            cq.Sketch()
            .rect(length, width)
            .reset()
            .vertices(">Y")          # select the two vertices at max Y (top long edge)
            .fillet(fillet_r)
        )
        print(f"[Step 1 - Sketch] Created rectangle {length}x{width} with two top corners filleted r={fillet_r}")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_count_step2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] BBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.4f}")
        rect_vol = length * width * height
        corner_sq = fillet_r * fillet_r * height
        circle_q  = math.pi * fillet_r * fillet_r * height / 4
        approx_vol = rect_vol - 2 * (corner_sq - circle_q)
        print(f"[Step 2 - Extrude] Approx expected volume: {approx_vol:.4f}")
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_count_step2}")
        print(f"[Step 2 - Extrude] BBox X {'PASS' if abs(bb.xlen - length) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Y {'PASS' if abs(bb.ylen - width) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Z {'PASS' if abs(bb.zlen - height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - approx_vol) < 1.0 else 'MISMATCH'}")
    
        # --- Step 3: Add two circular holes near the rounded corners ---
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_offset_x, hole_offset_y), (-hole_offset_x, hole_offset_y)])
            .hole(hole_d, height)
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        cyl_count_step3 = result.faces("%Cylinder").size()
        face_count3 = result.faces().size()
        hole_vol = 2 * math.pi * hole_r**2 * height
        expected_vol3 = approx_vol - hole_vol
        print(f"[Step 3 - Holes] BBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Holes] Volume: {vol3:.4f}")
        print(f"[Step 3 - Holes] Expected volume: {expected_vol3:.4f}")
        print(f"[Step 3 - Holes] Volume match {'PASS' if abs(vol3 - expected_vol3) < 1.0 else 'MISMATCH'}")
        print(f"[Step 3 - Holes] Cylindrical faces: {cyl_count_step3}")
        print(f"[Step 3 - Holes] Total faces: {face_count3}")
        print(f"[Step 3 - Holes] Volume reduced {'PASS' if vol3 < vol else 'MISMATCH'}")
    
        # Inspect face types
        plane_count = result.faces("%Plane").size()
        print(f"[Step 3 - Holes] Planar faces: {plane_count}")
        print(f"[Step 3 - Holes] Cyl faces: {cyl_count_step3} (holes=2, rounded_corners={cyl_count_step2})")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - width) < TOL,  f"Y width: expected {width}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen:.3f}"
    
        # Volume: less than full rectangle, greater than 0
        full_rect_vol = length * width * height
        assert result.val().Volume() < full_rect_vol, \
            f"Volume should be less than full rectangle {full_rect_vol:.2f}, got {result.val().Volume():.2f}"
        assert result.val().Volume() > 0, "Volume must be positive"
    
        # Volume close to expected
        expected_final_vol = approx_vol - hole_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) < 5.0, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical faces: at least 2 (the holes)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, \
            f"Expected at least 2 cylindrical faces (holes), got {cyl_faces}"
    
        # Holes are through-holes: points at hole centers should be outside solid
        solid = result.val()
        hole1_center = (hole_offset_x, hole_offset_y, height / 2)
        hole2_center = (-hole_offset_x, hole_offset_y, height / 2)
        assert not solid.isInside(hole1_center, tolerance=0.1), \
            f"Hole 1 center {hole1_center} should be empty (not inside solid)"
        assert not solid.isInside(hole2_center, tolerance=0.1), \
            f"Hole 2 center {hole2_center} should be empty (not inside solid)"
    
        # Rounded corners: top corners should be outside solid (material removed)
        top_corner1 = (length/2 - 1, width/2 - 1, height/2)
        top_corner2 = (-length/2 + 1, width/2 - 1, height/2)
        # These points near the rounded corners should be inside (just inside the fillet)
        # The actual corner tips (at exact corner) should be outside
        corner_tip1 = (length/2, width/2, height/2)
        corner_tip2 = (-length/2, width/2, height/2)
        assert not solid.isInside(corner_tip1, tolerance=0.1), \
            f"Corner tip 1 {corner_tip1} should be outside solid (rounded corner)"
        assert not solid.isInside(corner_tip2, tolerance=0.1), \
            f"Corner tip 2 {corner_tip2} should be outside solid (rounded corner)"
    
        # Bottom corners (not rounded) should be inside solid
        bottom_corner1 = (length/2 - 1, -width/2 + 1, height/2)
        bottom_corner2 = (-length/2 + 1, -width/2 + 1, height/2)
        assert solid.isInside(bottom_corner1, tolerance=0.1), \
            f"Bottom corner 1 {bottom_corner1} should be inside solid (not rounded)"
        assert solid.isInside(bottom_corner2, tolerance=0.1), \
            f"Bottom corner 2 {bottom_corner2} should be inside solid (not rounded)"
    
        # Symmetry: center of mass X should be ~0
        com = cq.Shape.centerOfMass(solid)
        print(f"[Final] Center of mass: x={com.x:.3f}, y={com.y:.3f}, z={com.z:.3f}")
        assert abs(com.x) < 0.5, f"Center of mass X should be ~0 (symmetric), got {com.x:.3f}"
        assert abs(com.z - height / 2) < 0.5, f"Center of mass Z should be ~{height/2}, got {com.z:.3f}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00986712/gpt_generated.stl')
