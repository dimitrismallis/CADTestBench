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
        length = 0.668421   # X dimension
        width  = 0.334211   # Y dimension
        height = 0.668421   # Z extrusion height
        circ_diameter = 0.2625
        circ_radius   = circ_diameter / 2.0  # 0.13125
    
        # Top-right corner of the rectangle (centered at origin):
        # x_max = length/2, y_max = width/2
        x_max = length / 2.0   # 0.3342105
        y_max = width  / 2.0   # 0.1671055
    
        # --- Step 1: Build the 2D sketch with circular cutout at top-right corner ---
        # Strategy: Use Sketch API
        # 1. Draw the full rectangle
        # 2. Subtract a circle centered at the top-right corner
        #    (only the quarter inside the rectangle is removed)
    
        s = (
            cq.Sketch()
            .rect(length, width)                          # full rectangle centered at origin
            .reset()
            .push([(x_max, y_max)])                       # push top-right corner point
            .circle(circ_radius, mode="s")                # subtract circle at that corner
            .reset()
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] length={length}, width={width}, circ_radius={circ_radius}")
        print(f"[Step 1 - Sketch] Top-right corner: ({x_max:.6f}, {y_max:.6f})")
        print(f"[Step 1 - Sketch] Circle diameter: {circ_diameter}, radius: {circ_radius}")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected bbox: x≈{length:.6f}, y≈{width:.6f}, z≈{height:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}")
    
        # Expected volume: rectangle area minus quarter-circle area, times height
        rect_area    = length * width
        qcirc_area   = math.pi * circ_radius**2 / 4.0
        expected_vol = (rect_area - qcirc_area) * height
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Total faces: {face_count}")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 1 for quarter-circle cutout)")
        print(f"[Step 2 - Extrude] Planar faces: {plane_faces}")
        print(f"[Step 2 - Extrude] BBox X match: {'PASS' if abs(bb.xlen - length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Y match: {'PASS' if abs(bb.ylen - width)  < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Z match: {'PASS' if abs(bb.zlen - height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 3: Verify the cutout is at the top-right corner ---
        # Check that the point just inside the top-right corner is NOT inside the solid
        # (it was removed by the circular cutout)
        solid = result.val()
        corner_inside_pt  = cq.Vector(x_max - 0.01, y_max - 0.01, height / 2.0)
        corner_outside_pt = cq.Vector(x_max - circ_radius * 0.5, y_max - circ_radius * 0.5, height / 2.0)
        center_pt         = cq.Vector(0.0, 0.0, height / 2.0)
    
        is_corner_inside = solid.isInside(corner_inside_pt)
        is_center_inside = solid.isInside(center_pt)
    
        print(f"[Step 3 - Cutout check] Point near top-right corner {(corner_inside_pt.x, corner_inside_pt.y)}: inside={is_corner_inside} (expected: False — removed by cutout)")
        print(f"[Step 3 - Cutout check] Center point (0,0): inside={is_center_inside} (expected: True)")
        print(f"[Step 3 - Cutout check] Corner removed: {'PASS' if not is_corner_inside else 'MISMATCH — corner not removed'}")
        print(f"[Step 3 - Cutout check] Center solid:   {'PASS' if is_center_inside else 'MISMATCH — center not solid'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - length) < TOL, f"BBox X: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width)  < TOL, f"BBox Y: expected {width},  got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"BBox Z: expected {height}, got {bb.zlen}"
    
        # Volume check: (rect - quarter_circle) * height
        rect_area    = length * width
        qcirc_area   = math.pi * circ_radius**2 / 4.0
        expected_vol = (rect_area - qcirc_area) * height
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical face: exactly 1 (the quarter-circle arc wall)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 1, f"Cylindrical faces: expected 1, got {cyl_count}"
    
        # The top-right corner region should be removed (not inside solid)
        solid = result.val()
        # Point very close to the corner, well within the circle radius
        test_pt_removed = cq.Vector(x_max - 0.02, y_max - 0.02, height / 2.0)
        dist_from_corner = math.sqrt(0.02**2 + 0.02**2)
        print(f"[Final] Test point distance from corner: {dist_from_corner:.4f}, circ_radius: {circ_radius:.4f}")
        # This point is at distance ~0.0283 from corner, inside the circle (radius 0.13125)
        assert not solid.isInside(test_pt_removed), \
            f"Top-right corner region should be removed but point {(test_pt_removed.x, test_pt_removed.y)} is inside solid"
    
        # Center of the block should be solid
        center_pt = cq.Vector(0.0, 0.0, height / 2.0)
        assert solid.isInside(center_pt), \
            f"Center of block should be inside solid"
    
        # Bottom-left corner region should be solid
        bl_pt = cq.Vector(-x_max + 0.05, -y_max + 0.05, height / 2.0)
        assert solid.isInside(bl_pt), \
            f"Bottom-left corner region should be inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00685823/gpt_generated.stl')
