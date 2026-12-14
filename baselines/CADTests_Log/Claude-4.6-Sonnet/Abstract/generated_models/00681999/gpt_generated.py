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
        rect_w = 90.0    # rectangle width
        rect_h = 60.0    # rectangle height (~2/3 of width: 60/90 = 0.667)
        sq_size = 30.0   # square cutout size (~1/3 of rectangle size)
        depth = 10.0     # extrusion depth
    
        # Rectangle centered at origin:
        #   x: -45 to +45, y: -30 to +30
        # Top edge center: (0, 30)
        # Square top edge at y=30, extends down to y=0 (center of rectangle)
        # Square centered horizontally: x: -15 to +15
    
        # --- Step 1: Create the outer rectangle profile using Sketch ---
        # The rectangle is centered at origin in XY plane
        # Square cutout: top edge at y=+30 (top of rect), bottom at y=0 (center)
        # Square center: x=0, y=+15 (midpoint between y=0 and y=30)
    
        sq_center_x = 0.0
        sq_center_y = rect_h / 2 - sq_size / 2  # = 30 - 15 = 15
    
        print(f"[Params] rect_w={rect_w}, rect_h={rect_h}, sq_size={sq_size}, depth={depth}")
        print(f"[Params] Rectangle: x=[-{rect_w/2}, {rect_w/2}], y=[-{rect_h/2}, {rect_h/2}]")
        print(f"[Params] Square center: ({sq_center_x}, {sq_center_y})")
        print(f"[Params] Square: x=[{sq_center_x - sq_size/2}, {sq_center_x + sq_size/2}], y=[{sq_center_y - sq_size/2}, {sq_center_y + sq_size/2}]")
        print(f"[Params] Square top edge at y={sq_center_y + sq_size/2} (should be {rect_h/2})")
        print(f"[Params] Square bottom edge at y={sq_center_y - sq_size/2} (should be 0.0)")
    
        # --- Step 2: Build the 2D sketch using Sketch API ---
        # Outer rectangle, then subtract the square
        sketch = (
            cq.Sketch()
            .rect(rect_w, rect_h)                                    # outer rectangle centered at origin
            .push([(sq_center_x, sq_center_y)])                      # push square center
            .rect(sq_size, sq_size, mode="s")                        # subtract square
        )
    
        # --- Debug: Step 2 ---
        print(f"\n[Step 2 - Sketch] Sketch created with outer rect and square cutout")
        print(f"[Step 2 - Sketch] Outer rect: {rect_w} x {rect_h}")
        print(f"[Step 2 - Sketch] Square cutout: {sq_size} x {sq_size} centered at ({sq_center_x}, {sq_center_y})")
    
        # --- Step 3: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(depth)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        expected_vol = (rect_w * rect_h - sq_size * sq_size) * depth
        print(f"\n[Step 3 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Extrude] Expected bbox: x={rect_w:.2f}, y={rect_h:.2f}, z={depth:.2f}")
        print(f"[Step 3 - Extrude] Volume: {vol:.4f}")
        print(f"[Step 3 - Extrude] Expected volume: {expected_vol:.4f}")
        print(f"[Step 3 - Extrude] Face count: {face_count}")
        print(f"[Step 3 - Extrude] BBox X: {'PASS' if abs(bb.xlen - rect_w) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] BBox Y: {'PASS' if abs(bb.ylen - rect_h) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] BBox Z: {'PASS' if abs(bb.zlen - depth) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] Volume: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Debug: Face inspection ---
        # The shape is a U-like profile extruded:
        # Faces: bottom (1) + top (1, with hole) + outer sides (4) + inner square walls (4) = 10 faces
        # Actually the top face has a square hole cut out, so it's 1 face with inner loop
        # Let's count planar faces
        planar_faces = result.faces("%Plane").size()
        print(f"\n[Step 3 - Faces] Total faces: {face_count}")
        print(f"[Step 3 - Faces] Planar faces: {planar_faces}")
        # Expected: 10 planar faces (bottom, top-with-hole, 4 outer sides, 4 inner square walls)
        print(f"[Step 3 - Faces] Expected: 10 planar faces")
        print(f"[Step 3 - Faces] {'PASS' if planar_faces == 10 else 'MISMATCH (check face count)'}")
    
        # Check the square cutout is at the correct position
        # The top face should have a square hole at the top-center
        # Check that a point inside the square cutout region is NOT inside the solid
        solid = result.val()
        # Point inside the square cutout (at mid-height of extrusion)
        pt_in_cutout = (0.0, 20.0, depth / 2)  # x=0, y=20 (inside square: y=[0,30]), z=5
        pt_in_solid = (40.0, 20.0, depth / 2)  # x=40 (outside square, inside rect)
        pt_outside = (50.0, 0.0, depth / 2)    # x=50 (outside rect)
    
        print(f"\n[Step 3 - Containment]")
        print(f"  Point in cutout {pt_in_cutout}: isInside={solid.isInside(pt_in_cutout)} (expected False)")
        print(f"  Point in solid  {pt_in_solid}: isInside={solid.isInside(pt_in_solid)} (expected True)")
        print(f"  Point outside   {pt_outside}: isInside={solid.isInside(pt_outside)} (expected False)")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = (rect_w * rect_h - sq_size * sq_size) * depth
    
        # Bounding box checks
        assert abs(bb.xlen - rect_w) < TOL, f"BBox X: expected {rect_w}, got {bb.xlen}"
        assert abs(bb.ylen - rect_h) < TOL, f"BBox Y: expected {rect_h}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"BBox Z: expected {depth}, got {bb.zlen}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {vol:.2f}"
    
        # Face count: 10 planar faces for this U-profile extrusion
        assert result.faces("%Plane").size() == 10, \
            f"Planar face count: expected 10, got {result.faces('%Plane').size()}"
    
        # Containment checks
        solid = result.val()
        # Point inside the square cutout should NOT be inside the solid
        assert not solid.isInside(cq.Vector(*pt_in_cutout)), \
            f"Point {pt_in_cutout} should be in the cutout (not inside solid)"
        # Point in the solid body should be inside
        assert solid.isInside(cq.Vector(*pt_in_solid)), \
            f"Point {pt_in_solid} should be inside the solid"
        # Point outside the rectangle should not be inside
        assert not solid.isInside(cq.Vector(*pt_outside)), \
            f"Point {pt_outside} should be outside the solid"
    
        # Square cutout top edge coincident with top of rectangle (y=30)
        # The top of the bounding box in Y should be rect_h/2 = 30
        assert abs(bb.ymax - rect_h / 2) < TOL, \
            f"Top Y: expected {rect_h/2}, got {bb.ymax}"
        # Square cutout bottom at y=0 (center of rectangle)
        # Check that a point at y=0 (center) is inside the solid (below the cutout)
        pt_center_below = (0.0, -10.0, depth / 2)  # below center, should be solid
        assert solid.isInside(cq.Vector(*pt_center_below)), \
            f"Point {pt_center_below} should be inside the solid (below cutout)"
    
        # Height/width ratio check
        assert abs(rect_h / rect_w - 2/3) < 0.01, \
            f"Height/width ratio: expected {2/3:.4f}, got {rect_h/rect_w:.4f}"
    
        # Square size is ~1/3 of rectangle width
        assert abs(sq_size / rect_w - 1/3) < 0.01, \
            f"Square/rect ratio: expected {1/3:.4f}, got {sq_size/rect_w:.4f}"
    
        print("\n[Final Verification] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681999/gpt_generated.stl')
