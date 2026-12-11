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
        rect_length = 120.0      # total length of the wrench body (center-to-center of circles)
        rect_width  = 18.0       # width of the rectangle / wrench handle
        thickness   = 8.0        # extrusion thickness (depth of wrench)
    
        r_large = 22.0           # radius of the larger circle end
        r_small = 16.0           # radius of the smaller circle end
    
        hole_r_large = 12.0      # radius of hole in large end
        hole_r_small =  8.0      # radius of hole in small end
    
        # Centers of the two circles along X axis
        cx_large = -rect_length / 2.0   # left end (larger)
        cx_small =  rect_length / 2.0   # right end (smaller)
    
        # --- Step 1: Build 2D profile using Sketch API ---
        # Strategy: place two filled circles at each end, plus a rectangle in the middle,
        # then take the union (hull) to get the wrench outline.
        # We use cq.Sketch with two circles and a rectangle, fused together.
    
        sketch = (
            cq.Sketch()
            # Large circle at left end
            .push([(cx_large, 0)])
            .circle(r_large, mode="a")
            .reset()
            # Small circle at right end
            .push([(cx_small, 0)])
            .circle(r_small, mode="a")
            .reset()
            # Rectangle connecting the two ends (handle body)
            .push([(0, 0)])
            .rect(rect_length, rect_width, mode="a")
            .reset()
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Sketch created with two circles + rectangle")
        print(f"[Step 1 - Sketch] Large circle center: ({cx_large}, 0), radius: {r_large}")
        print(f"[Step 1 - Sketch] Small circle center: ({cx_small}, 0), radius: {r_small}")
        print(f"[Step 1 - Sketch] Rectangle: {rect_length} x {rect_width} centered at origin")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        expected_xlen = rect_length + r_large + r_small
        expected_ylen = 2 * r_large  # large circle dominates Y
        print(f"[Step 2 - Extrude] Expected xlen ~{expected_xlen:.2f}, ylen ~{expected_ylen:.2f}, zlen={thickness:.2f}")
        print(f"[Step 2 - Extrude] Volume: {result.val().Volume():.2f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        print(f"[Step 2 - Extrude] xlen PASS" if abs(bb.xlen - expected_xlen) < 1.0 else f"[Step 2 - Extrude] xlen MISMATCH: got {bb.xlen:.2f}, expected ~{expected_xlen:.2f}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb.zlen - thickness) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3: Cut hole in large circle end ---
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(cx_large, 0)])
            .hole(hole_r_large * 2)   # hole() takes diameter
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol_after_large_hole = result.val().Volume()
        print(f"\n[Step 3 - Large hole] Volume after large hole: {vol_after_large_hole:.2f}")
        print(f"[Step 3 - Large hole] Cylindrical faces: {result.faces('%Cylinder').size()}")
        print(f"[Step 3 - Large hole] {'PASS' if result.faces('%Cylinder').size() >= 1 else 'MISMATCH: expected at least 1 cylindrical face'}")
    
        # --- Step 4: Cut hole in small circle end ---
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(cx_small, 0)])
            .hole(hole_r_small * 2)   # hole() takes diameter
        )
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol_final = result.val().Volume()
        cyl_faces = result.faces('%Cylinder').size()
        print(f"\n[Step 4 - Small hole] Volume after small hole: {vol_final:.2f}")
        print(f"[Step 4 - Small hole] Cylindrical faces: {cyl_faces}")
        print(f"[Step 4 - Small hole] {'PASS' if cyl_faces >= 2 else 'MISMATCH: expected at least 2 cylindrical faces'}")
        print(f"[Step 4 - Small hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        bb = result.val().BoundingBox()
    
        # X extent: from left circle edge to right circle edge
        expected_xlen = rect_length + r_large + r_small
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X length: expected ~{expected_xlen:.2f}, got {bb.xlen:.2f}"
    
        # Y extent: dominated by the larger circle diameter
        expected_ylen = 2 * r_large
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y length: expected ~{expected_ylen:.2f}, got {bb.ylen:.2f}"
    
        # Z extent: extrusion thickness
        assert abs(bb.zlen - thickness) < 0.01, \
            f"Z thickness: expected {thickness:.2f}, got {bb.zlen:.2f}"
    
        # Volume: should be less than solid (two holes removed)
        large_hole_vol = math.pi * hole_r_large**2 * thickness
        small_hole_vol = math.pi * hole_r_small**2 * thickness
        assert vol_final < vol_after_large_hole, \
            "Volume should decrease after cutting small hole"
        assert vol_final > 0, "Volume must be positive"
    
        # Cylindrical faces: at least 2 (one per hole)
        assert cyl_faces >= 2, \
            f"Expected at least 2 cylindrical faces (holes), got {cyl_faces}"
    
        # Check holes exist by probing points inside each hole
        solid = result.val()
        # Points at center of each hole, mid-thickness — should be OUTSIDE the solid
        mid_z = thickness / 2.0
        pt_large_hole = cq.Vector(cx_large, 0, mid_z)
        pt_small_hole = cq.Vector(cx_small, 0, mid_z)
        assert not solid.isInside(pt_large_hole), \
            f"Point {pt_large_hole} should be inside the large hole (outside solid)"
        assert not solid.isInside(pt_small_hole), \
            f"Point {pt_small_hole} should be inside the small hole (outside solid)"
    
        # Points on the wrench body (handle center) should be INSIDE the solid
        pt_handle = cq.Vector(0, 0, mid_z)
        assert solid.isInside(pt_handle), \
            f"Point {pt_handle} should be inside the wrench handle"
    
        print("\n[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997229/gpt_generated.stl')
