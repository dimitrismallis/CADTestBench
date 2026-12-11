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
        rect_length = 0.75        # X dimension (longer side)
        rect_width  = 0.448905    # Y dimension (shorter side)
        extrude_depth = 0.136861  # Z extrusion depth
    
        hole_length = 0.328467    # X dimension of each hole
        hole_width  = 0.229927    # Y dimension of each hole
        gap_between = 0.104015    # gap between the two holes in X
    
        # Fillet radius for rounded corners of holes
        fillet_r = 0.02
    
        # Hole centers: symmetrically placed about X=0
        # Each hole center at X = ±(gap/2 + hole_length/2)
        hole_cx = gap_between / 2.0 + hole_length / 2.0
        hole_cy = 0.0  # centered in Y
    
        print(f"[Params] rect: {rect_length} x {rect_width}, extrude: {extrude_depth}")
        print(f"[Params] hole: {hole_length} x {hole_width}, gap: {gap_between}")
        print(f"[Params] hole centers at X = ±{hole_cx:.6f}, Y = {hole_cy}")
        print(f"[Params] hole outer edge X = {hole_cx + hole_length/2:.6f}, rect half-X = {rect_length/2:.6f}")
        print(f"[Params] hole outer edge Y = {hole_width/2:.6f}, rect half-Y = {rect_width/2:.6f}")
    
        # --- Step 1: Create the outer solid block ---
        result = cq.Workplane("XY").box(rect_length, rect_width, extrude_depth)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_length * rect_width * extrude_depth
        print(f"\n[Step 1 - Base box] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected: {rect_length} x {rect_width} x {extrude_depth}")
        print(f"[Step 1 - Base box] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - rect_length) < 0.001 and abs(bb.ylen - rect_width) < 0.001 and abs(bb.zlen - extrude_depth) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut the two rectangular holes with rounded corners ---
        # We'll use the Sketch API to create rounded rectangles and subtract them
    
        # Build a sketch with two rounded-corner rectangular holes
        # Using the Sketch API for rounded rectangles
        sketch = (
            cq.Sketch()
            .push([(hole_cx, hole_cy)])
            .rect(hole_length, hole_width)
            .reset()
            .push([(-hole_cx, hole_cy)])
            .rect(hole_length, hole_width)
            .reset()
            .vertices()
            .fillet(fillet_r)
        )
    
        # Cut the holes through the block
        result = (
            result
            .faces(">Z").workplane()
            .placeSketch(sketch)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        hole_area = hole_length * hole_width  # approximate (ignoring fillet)
        # More accurate: subtract corner squares, add quarter circles
        corner_sq = fillet_r * fillet_r
        quarter_circle = math.pi * fillet_r * fillet_r / 4.0
        fillet_correction = 4 * (quarter_circle - corner_sq)
        hole_area_filleted = hole_area + fillet_correction
        expected_vol_with_holes = rect_length * rect_width * extrude_depth - 2 * hole_area_filleted * extrude_depth
        print(f"\n[Step 2 - Holes cut] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Holes cut] Volume: {vol:.6f}, Expected ~{expected_vol_with_holes:.6f}")
        print(f"[Step 2 - Holes cut] Faces: {result.faces().size()}")
        print(f"[Step 2 - Holes cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 8 for 4 rounded corners × 2 holes)")
        print(f"[Step 2 - Holes cut] {'PASS' if abs(bb.xlen - rect_length) < 0.001 and abs(bb.ylen - rect_width) < 0.001 and abs(bb.zlen - extrude_depth) < 0.001 else 'MISMATCH: bounding box changed unexpectedly'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box should match the outer rectangle dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - rect_length) < TOL, f"X length: expected {rect_length}, got {bb.xlen}"
        assert abs(bb.ylen - rect_width) < TOL, f"Y width: expected {rect_width}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_depth) < TOL, f"Z depth: expected {extrude_depth}, got {bb.zlen}"
    
        # Volume should be less than solid block (holes removed)
        solid_vol = rect_length * rect_width * extrude_depth
        actual_vol = result.val().Volume()
        assert actual_vol < solid_vol, f"Volume should be less than solid {solid_vol:.6f}, got {actual_vol:.6f}"
        assert actual_vol > 0, f"Volume must be positive, got {actual_vol}"
    
        # Should have cylindrical faces from rounded corners (8 = 4 corners × 2 holes)
        cyl_faces = result.faces('%Cylinder').size()
        assert cyl_faces == 8, f"Expected 8 cylindrical faces (rounded corners), got {cyl_faces}"
    
        # Holes should go all the way through (check with facesIntersectedByLine)
        shape = result.val()
        # Check that a point inside hole 1 is NOT inside the solid
        hole1_center = cq.Vector(hole_cx, hole_cy, extrude_depth / 2.0)
        assert not shape.isInside(hole1_center), f"Point inside hole 1 should NOT be inside solid"
        hole2_center = cq.Vector(-hole_cx, hole_cy, extrude_depth / 2.0)
        assert not shape.isInside(hole2_center), f"Point inside hole 2 should NOT be inside solid"
    
        # Check that a point in the solid body IS inside
        body_point = cq.Vector(0.0, 0.0, extrude_depth / 2.0)  # center gap between holes
        assert shape.isInside(body_point), f"Point in solid body should be inside"
    
        # Volume check: holes remove approximately 2 * hole_area * depth
        approx_hole_vol = 2 * hole_length * hole_width * extrude_depth
        expected_vol_approx = solid_vol - approx_hole_vol
        assert abs(actual_vol - expected_vol_approx) / solid_vol < 0.15, \
            f"Volume {actual_vol:.6f} too far from expected ~{expected_vol_approx:.6f}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] BBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"[Final] Volume: {actual_vol:.6f} (solid would be {solid_vol:.6f})")
        print(f"[Final] Cylindrical faces: {cyl_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997878/gpt_generated.stl')
