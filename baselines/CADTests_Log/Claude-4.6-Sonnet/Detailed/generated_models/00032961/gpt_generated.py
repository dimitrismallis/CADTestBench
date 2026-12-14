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
        rect_length = 1.49973   # length of the rectangular portion (between semi-circle centers)
        rect_width  = 0.16071   # width of the rectangle (= diameter of semi-circles)
        extrude_h   = 0.05357   # extrusion height
        hole_dia    = 0.080357  # hole diameter
        radius      = rect_width / 2.0  # semi-circle radius = 0.080355
    
        # Total bounding length = rect_length + 2*radius = rect_length + rect_width
        total_length = rect_length + rect_width  # 1.49973 + 0.16071 = 1.66044
    
        # slot2D(length, diameter) uses length as the TOTAL bounding box length
        # So we pass total_length as the slot2D length parameter
        slot_length = total_length   # = 1.66044
        slot_diam   = rect_width     # = 0.16071
    
        # Semi-circle centers are at x = ±(rect_length/2) from origin
        # = ±((total_length - rect_width)/2) = ±0.749865
        semi_center_x = rect_length / 2.0  # = 0.749865
    
        print(f"[Params] rect_length={rect_length}, rect_width={rect_width}, radius={radius:.6f}")
        print(f"[Params] total_length={total_length:.6f}, semi_center_x={semi_center_x:.6f}")
        print(f"[Params] slot_length={slot_length:.6f}, slot_diam={slot_diam:.6f}")
        print(f"[Params] extrude_h={extrude_h}, hole_dia={hole_dia}")
    
        # --- Step 1: Build the stadium profile using slot2D ---
        # slot2D(length, diameter): length = total bounding box X, diameter = total bounding box Y
        result = (
            cq.Workplane("XY")
            .slot2D(slot_length, slot_diam, angle=0)
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        expected_xlen = total_length   # 1.66044
        expected_ylen = rect_width     # 0.16071
        expected_zlen = extrude_h      # 0.05357
        print(f"\n[Step 1 - Stadium extrude] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Stadium extrude] Expected:    x={expected_xlen:.5f}, y={expected_ylen:.5f}, z={expected_zlen:.5f}")
        vol = result.val().Volume()
        # Stadium area = rect portion + full circle (two semi-circles)
        # rect portion center-to-center = rect_length, width = rect_width
        # circle area = pi * radius^2
        approx_vol = (rect_length * rect_width + math.pi * radius**2) * extrude_h
        print(f"[Step 1 - Stadium extrude] Volume: {vol:.6f}, approx expected: {approx_vol:.6f}")
        face_count = result.faces().size()
        print(f"[Step 1 - Stadium extrude] Face count: {face_count} (expected: 6 = top+bottom+2 long sides+2 semi-cyl)")
        xpass = abs(bb.xlen - expected_xlen) < 0.001
        ypass = abs(bb.ylen - expected_ylen) < 0.001
        zpass = abs(bb.zlen - expected_zlen) < 0.001
        print(f"[Step 1] {'PASS' if xpass and ypass and zpass else 'MISMATCH: bounding box wrong'}")
    
        # --- Step 2: Add two holes near the centers of the semi-circular ends ---
        # Semi-circle centers at x = ±semi_center_x = ±0.749865, y = 0
        hole_x_pos =  semi_center_x   # +0.749865
        hole_x_neg = -semi_center_x   # -0.749865
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_x_pos, 0), (hole_x_neg, 0)])
            .hole(hole_dia)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = 2 * math.pi * (hole_dia / 2.0)**2 * extrude_h
        expected_vol2 = approx_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Holes] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Holes] Volume: {vol2:.6f}, expected ~{expected_vol2:.6f}")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} (expected: 4 = 2 semi-circle sides + 2 hole walls)")
        xpass2 = abs(bb2.xlen - expected_xlen) < 0.001
        ypass2 = abs(bb2.ylen - expected_ylen) < 0.001
        zpass2 = abs(bb2.zlen - expected_zlen) < 0.001
        print(f"[Step 2] {'PASS' if xpass2 and ypass2 and zpass2 else 'MISMATCH: bounding box changed unexpectedly'}")
        print(f"[Step 2] Cyl faces {'PASS' if cyl_faces == 4 else 'MISMATCH: expected 4 cylindrical faces'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - total_length) < TOL, \
            f"X bounding box: expected {total_length:.5f}, got {bb_final.xlen:.5f}"
        assert abs(bb_final.ylen - rect_width) < TOL, \
            f"Y bounding box: expected {rect_width:.5f}, got {bb_final.ylen:.5f}"
        assert abs(bb_final.zlen - extrude_h) < TOL, \
            f"Z bounding box: expected {extrude_h:.5f}, got {bb_final.zlen:.5f}"
    
        # Volume check: stadium area minus 2 holes, times height
        stadium_area   = rect_length * rect_width + math.pi * radius**2
        hole_area      = 2 * math.pi * (hole_dia / 2.0)**2
        expected_vol_f = (stadium_area - hole_area) * extrude_h
        actual_vol     = result.val().Volume()
        assert abs(actual_vol - expected_vol_f) / expected_vol_f < 0.05, \
            f"Volume: expected ~{expected_vol_f:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical faces: 2 from semi-circular ends + 2 from holes = 4
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 4, \
            f"Cylindrical faces: expected 4 (2 semi-circle + 2 holes), got {cyl_count}"
    
        # Planar faces: bottom, top, 2 long sides = 4
        planar_count = result.faces("%Plane").size()
        assert planar_count >= 4, \
            f"Planar faces: expected at least 4, got {planar_count}"
    
        # Hole presence: center of each hole should be OUTSIDE the solid
        solid_shape = result.val()
        hole1_center = cq.Vector(hole_x_pos, 0, extrude_h / 2.0)
        hole2_center = cq.Vector(hole_x_neg, 0, extrude_h / 2.0)
        assert not solid_shape.isInside(hole1_center, tolerance=1e-4), \
            f"Hole 1 center should be outside solid (inside hole), but isInside returned True"
        assert not solid_shape.isInside(hole2_center, tolerance=1e-4), \
            f"Hole 2 center should be outside solid (inside hole), but isInside returned True"
    
        # Body center should be inside the solid
        body_center = cq.Vector(0, 0, extrude_h / 2.0)
        assert solid_shape.isInside(body_center, tolerance=1e-4), \
            f"Body center should be inside solid, but isInside returned False"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] BoundingBox: {bb_final.xlen:.5f} x {bb_final.ylen:.5f} x {bb_final.zlen:.5f}")
        print(f"[Final] Volume: {actual_vol:.6f}")
        print(f"[Final] Cylindrical faces: {cyl_count}, Planar faces: {planar_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00032961/gpt_generated.stl')
