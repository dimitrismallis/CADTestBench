import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        circle_diameter = 0.358436
        circle_radius = circle_diameter / 2  # 0.179218
    
        rect_width = 0.192347       # narrow dimension of stem
        ref_width = 0.592709        # reference width
        stem_height = 7 * ref_width  # ≈ 4.148963 (long dimension of stem in 2D)
    
        overlap = 0.02193           # how much stem bottom overlaps into circle
        extrude_depth = 0.029536
    
        hole_diameter = 0.052367
        hole_radius = hole_diameter / 2
        hole_from_top = 0.048552    # distance from top edge to hole center
    
        # Derived geometry
        # Circle centered at origin (0, 0)
        # Rectangle: centered on X=0, bottom at y = circle_radius - overlap
        rect_bottom_y = circle_radius - overlap   # 0.179218 - 0.02193 = 0.157288
        rect_top_y = rect_bottom_y + stem_height  # 0.157288 + 4.148963 = 4.306251
        rect_center_y = (rect_bottom_y + rect_top_y) / 2
    
        hole_center_y = rect_top_y - hole_from_top  # 4.306251 - 0.048552 = 4.257699
        hole_center_x = 0.0
    
        print(f"[Params] circle_radius={circle_radius:.6f}")
        print(f"[Params] stem_height={stem_height:.6f}")
        print(f"[Params] rect_bottom_y={rect_bottom_y:.6f}, rect_top_y={rect_top_y:.6f}")
        print(f"[Params] rect_center_y={rect_center_y:.6f}")
        print(f"[Params] hole_center_y={hole_center_y:.6f}")
    
        # --- Step 1: Create the circle (bulb) as a 2D face ---
        # We'll build the profile using Sketch API for precise control
        # Circle centered at (0, 0), rectangle centered at (0, rect_center_y)
    
        # Build circle shape
        circle_wp = cq.Workplane("XY").circle(circle_radius)
    
        # --- Debug: Step 1 ---
        bb1 = circle_wp.val().BoundingBox()
        print(f"[Step 1 - Circle wire] BoundingBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}")
        print(f"[Step 1 - Circle wire] Expected diameter: {circle_diameter:.6f}")
        print(f"[Step 1 - Circle wire] {'PASS' if abs(bb1.xlen - circle_diameter) < 0.001 else 'MISMATCH: circle diameter wrong'}")
    
        # --- Step 2: Create the rectangle (stem) ---
        # Rectangle centered at (0, rect_center_y), width=rect_width, height=stem_height
        rect_wp = cq.Workplane("XY").center(0, rect_center_y).rect(rect_width, stem_height)
    
        # --- Debug: Step 2 ---
        bb2 = rect_wp.val().BoundingBox()
        print(f"[Step 2 - Rect wire] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}")
        print(f"[Step 2 - Rect wire] Expected: x={rect_width:.6f}, y={stem_height:.6f}")
        print(f"[Step 2 - Rect wire] {'PASS' if abs(bb2.xlen - rect_width) < 0.001 and abs(bb2.ylen - stem_height) < 0.001 else 'MISMATCH: rect dims wrong'}")
    
        # --- Step 3: Build the combined 2D profile using Sketch ---
        # Use Sketch to union circle and rectangle, then subtract hole
        # Circle at (0,0), rectangle at (0, rect_center_y)
    
        sketch = (
            cq.Sketch()
            # Add circle (bulb)
            .circle(circle_radius, mode="a")
            # Add rectangle (stem) - positioned relative to sketch origin
            .push([(0, rect_center_y)])
            .rect(rect_width, stem_height, mode="a")
            # Subtract the small hole near top
            .push([(hole_center_x, hole_center_y)])
            .circle(hole_radius, mode="s")
        )
    
        # --- Debug: Step 3 ---
        print(f"[Step 3 - Sketch] Sketch created with circle + rect + hole subtraction")
        print(f"[Step 3 - Sketch] hole_center=({hole_center_x:.4f}, {hole_center_y:.4f}), hole_radius={hole_radius:.6f}")
    
        # --- Step 4: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_depth)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        print(f"[Step 4 - Extruded] BoundingBox: x={bb4.xlen:.4f}, y={bb4.ylen:.4f}, z={bb4.zlen:.4f}")
        print(f"[Step 4 - Extruded] Expected z={extrude_depth:.6f}")
        print(f"[Step 4 - Extruded] Volume: {result.val().Volume():.6f}")
        print(f"[Step 4 - Extruded] Faces: {result.faces().size()}")
        print(f"[Step 4 - Extruded] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 4 - Extruded] {'PASS' if abs(bb4.zlen - extrude_depth) < 0.001 else 'MISMATCH: extrude depth wrong'}")
    
        # Estimate volume for verification
        # Circle area
        circle_area = math.pi * circle_radius**2
        # Rectangle area
        rect_area = rect_width * stem_height
        # Overlap area (approximate - the overlap region is inside both)
        # The overlap is a rectangle of width rect_width and height overlap (approx, ignoring circle curvature)
        # Actually the overlap is the part of the rectangle that's inside the circle
        # For a rough estimate: overlap_area ≈ rect_width * overlap (small strip)
        overlap_area_approx = rect_width * overlap
        # Hole area
        hole_area = math.pi * hole_radius**2
        # Total 2D area ≈ circle_area + rect_area - overlap_area - hole_area
        total_area_approx = circle_area + rect_area - overlap_area_approx - hole_area
        expected_vol_approx = total_area_approx * extrude_depth
        print(f"[Step 4 - Volume check] Approx expected volume: {expected_vol_approx:.6f}")
        print(f"[Step 4 - Volume check] Actual volume: {result.val().Volume():.6f}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Z dimension = extrude depth
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z (extrude depth): expected {extrude_depth}, got {bb.zlen}"
    
        # X dimension: should be max of circle_diameter and rect_width
        expected_xlen = circle_diameter  # circle is wider than rect
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X (width): expected {expected_xlen:.6f}, got {bb.xlen:.6f}"
    
        # Y dimension: from bottom of circle to top of rectangle
        # circle bottom = -circle_radius = -0.179218
        # rect top = rect_top_y = 4.306251
        expected_ylen = circle_radius + rect_top_y
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y (height): expected {expected_ylen:.6f}, got {bb.ylen:.6f}"
    
        # Should have cylindrical faces (circle bulb + hole)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces >= 2, \
            f"Cylindrical faces: expected >= 2 (bulb + hole), got {cyl_faces}"
    
        # Volume should be positive and reasonable
        vol = result.val().Volume()
        assert vol > 0, f"Volume must be positive, got {vol}"
    
        # Volume should be roughly in expected range (within 20% of approximation)
        assert abs(vol - expected_vol_approx) / expected_vol_approx < 0.20, \
            f"Volume: expected ~{expected_vol_approx:.6f}, got {vol:.6f}"
    
        # Check hole exists: a point at hole center should be outside the solid
        hole_test_point = (hole_center_x, hole_center_y, extrude_depth / 2)
        solid_shape = result.val()
        is_inside = solid_shape.isInside(hole_test_point)
        assert not is_inside, \
            f"Hole test: point {hole_test_point} should be outside (in hole), but isInside={is_inside}"
    
        # Check bulb exists: a point at circle center should be inside
        bulb_test_point = (0.0, 0.0, extrude_depth / 2)
        is_bulb_inside = solid_shape.isInside(bulb_test_point)
        assert is_bulb_inside, \
            f"Bulb test: point {bulb_test_point} should be inside solid, but isInside={is_bulb_inside}"
    
        # Check stem exists: a point in the middle of the stem should be inside
        stem_mid_y = (rect_bottom_y + rect_top_y) / 2
        stem_test_point = (0.0, stem_mid_y, extrude_depth / 2)
        is_stem_inside = solid_shape.isInside(stem_test_point)
        assert is_stem_inside, \
            f"Stem test: point {stem_test_point} should be inside solid, but isInside={is_stem_inside}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998074/gpt_generated.stl')
