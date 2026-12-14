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
        # Center equilateral triangle: side = 60mm
        side = 60.0
        center_height = side * math.sqrt(3) / 2  # ≈ 51.96mm
    
        # Center triangle vertices (base on y=0, centered at x=0)
        c_left  = (-30.0, 0.0)
        c_right = ( 30.0, 0.0)
        c_apex  = (  0.0, center_height)
    
        # Left scalene acute triangle: base from x=-60 to x=-30
        # Apex at (-50, 28) to make it scalene and acute
        l_left  = (-60.0, 0.0)
        l_right = (-30.0, 0.0)   # shared with c_left base
        l_apex  = (-50.0, 28.0)
    
        # Right scalene acute triangle: base from x=30 to x=60
        # Apex at (50, 28) — mirror of left
        r_left  = ( 30.0, 0.0)   # shared with c_right base
        r_right = ( 60.0, 0.0)
        r_apex  = ( 50.0, 28.0)
    
        # Verify left triangle is scalene and acute
        def dist(p1, p2):
            return math.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
    
        def is_acute(a, b, c):
            # Check all angles < 90 using dot products
            sides = sorted([dist(a,b), dist(b,c), dist(a,c)])
            return sides[0]**2 + sides[1]**2 > sides[2]**2
    
        def is_scalene(a, b, c):
            d1, d2, d3 = dist(a,b), dist(b,c), dist(a,c)
            return abs(d1-d2) > 0.01 and abs(d2-d3) > 0.01 and abs(d1-d3) > 0.01
    
        left_acute   = is_acute(l_left, l_apex, l_right)
        left_scalene = is_scalene(l_left, l_apex, l_right)
        right_acute   = is_acute(r_left, r_apex, r_right)
        right_scalene = is_scalene(r_left, r_apex, r_right)
    
        print(f"[Params] Center triangle height: {center_height:.4f}mm")
        print(f"[Params] Left triangle - acute: {left_acute}, scalene: {left_scalene}")
        print(f"[Params] Right triangle - acute: {right_acute}, scalene: {right_scalene}")
        print(f"[Params] Left sides: {dist(l_left,l_apex):.3f}, {dist(l_apex,l_right):.3f}, {dist(l_left,l_right):.3f}")
        print(f"[Params] Right sides: {dist(r_left,r_apex):.3f}, {dist(r_apex,r_right):.3f}, {dist(r_left,r_right):.3f}")
    
        # --- Step 1: Build the combined mountain profile polygon ---
        # Outer boundary going counterclockwise (for correct face normal):
        # Start at bottom-left, go around the profile
        # The profile: bottom-left → left apex → valley1 → center apex → valley2 → right apex → bottom-right → back
        # All base points are at y=0, connected as one base line
    
        profile_pts = [
            l_left,   # (-60, 0)
            l_apex,   # (-50, 28)
            l_right,  # (-30, 0)  = c_left
            c_apex,   # (0, ~51.96)
            c_right,  # (30, 0)   = r_left
            r_apex,   # (50, 28)
            r_right,  # (60, 0)
        ]
    
        print(f"\n[Step 1] Profile polygon vertices:")
        for i, pt in enumerate(profile_pts):
            print(f"  [{i}] ({pt[0]:.2f}, {pt[1]:.2f})")
    
        # Build the 2D profile using CadQuery wire
        # Use polyline to create the closed profile
        result = (
            cq.Workplane("XY")
            .moveTo(profile_pts[0][0], profile_pts[0][1])
            .lineTo(profile_pts[1][0], profile_pts[1][1])
            .lineTo(profile_pts[2][0], profile_pts[2][1])
            .lineTo(profile_pts[3][0], profile_pts[3][1])
            .lineTo(profile_pts[4][0], profile_pts[4][1])
            .lineTo(profile_pts[5][0], profile_pts[5][1])
            .lineTo(profile_pts[6][0], profile_pts[6][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = result.wires().size()
        print(f"\n[Step 1 - Profile Wire] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Profile Wire] {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the profile ---
        extrude_depth = 20.0
        result = result.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox:")
        print(f"  xlen={bb.xlen:.3f} (expected: 120.0)")
        print(f"  ylen={bb.ylen:.3f} (expected: {center_height:.3f})")
        print(f"  zlen={bb.zlen:.3f} (expected: {extrude_depth:.1f})")
        print(f"  xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}")
        print(f"  ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}")
        print(f"  zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f}")
    
        vol = result.val().Volume()
        # Compute expected volume = area of profile * depth
        # Area of profile = area of center equilateral + area of left scalene + area of right scalene
        def triangle_area(p1, p2, p3):
            return abs((p2[0]-p1[0])*(p3[1]-p1[1]) - (p3[0]-p1[0])*(p2[1]-p1[1])) / 2.0
    
        area_center = triangle_area(c_left, c_apex, c_right)
        area_left   = triangle_area(l_left, l_apex, l_right)
        area_right  = triangle_area(r_left, r_apex, r_right)
        total_area  = area_center + area_left + area_right
        expected_vol = total_area * extrude_depth
    
        print(f"\n[Step 2 - Volume]")
        print(f"  Center triangle area: {area_center:.3f} mm²")
        print(f"  Left triangle area:   {area_left:.3f} mm²")
        print(f"  Right triangle area:  {area_right:.3f} mm²")
        print(f"  Total profile area:   {total_area:.3f} mm²")
        print(f"  Expected volume:      {expected_vol:.3f} mm³")
        print(f"  Actual volume:        {vol:.3f} mm³")
        print(f"  Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"\n[Step 2 - Faces] Face count: {face_count}")
        # Expected faces: 2 triangular end faces (front/back) + 7 side faces (one per edge of polygon)
        # = 2 + 7 = 9 faces
        print(f"  Expected: 9 faces (2 profile faces + 7 side faces)")
        print(f"  {'PASS' if face_count == 9 else 'MISMATCH: face count wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 120.0) < TOL, f"X extent: expected 120.0, got {bb.xlen:.4f}"
        assert abs(bb.ylen - center_height) < TOL, f"Y extent: expected {center_height:.4f}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_depth) < TOL, f"Z extent: expected {extrude_depth:.1f}, got {bb.zlen:.4f}"
        assert abs(bb.xmin - (-60.0)) < TOL, f"xmin: expected -60.0, got {bb.xmin:.4f}"
        assert abs(bb.xmax - 60.0) < TOL, f"xmax: expected 60.0, got {bb.xmax:.4f}"
        assert abs(bb.ymin - 0.0) < TOL, f"ymin: expected 0.0, got {bb.ymin:.4f}"
        assert abs(bb.ymax - center_height) < TOL, f"ymax: expected {center_height:.4f}, got {bb.ymax:.4f}"
    
        # Volume check
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count check
        assert result.faces().size() == 9, \
            f"Face count: expected 9, got {result.faces().size()}"
    
        # The profile should have exactly 2 planar faces parallel to XY (front and back)
        z_parallel_faces = result.faces("|Z").size()
        print(f"\n[Final] Faces parallel to Z (|Z): {z_parallel_faces}")
        # The two profile faces (front/back) are parallel to XY plane, so their normals are along Z
        assert z_parallel_faces == 2, \
            f"Faces parallel to XY (profile faces): expected 2, got {z_parallel_faces}"
    
        # Check the model is a single solid
        solid_count = result.solids().size()
        assert solid_count == 1, f"Solid count: expected 1, got {solid_count}"
    
        # Check left triangle properties (scalene and acute)
        assert left_scalene, "Left triangle should be scalene (all sides different)"
        assert left_acute,   "Left triangle should be acute (all angles < 90°)"
        assert right_scalene, "Right triangle should be scalene (all sides different)"
        assert right_acute,   "Right triangle should be acute (all angles < 90°)"
    
        # Check center triangle is equilateral
        c_s1 = dist(c_left, c_apex)
        c_s2 = dist(c_apex, c_right)
        c_s3 = dist(c_left, c_right)
        assert abs(c_s1 - c_s2) < 0.01 and abs(c_s2 - c_s3) < 0.01, \
            f"Center triangle should be equilateral: sides {c_s1:.3f}, {c_s2:.3f}, {c_s3:.3f}"
    
        # Check that the model contains the apex of the center triangle
        center_apex_inside = result.val().isInside(cq.Vector(0, center_height * 0.9, extrude_depth / 2))
        assert center_apex_inside, "Point near center apex should be inside the solid"
    
        # Check that a point above the center apex is outside
        above_apex = result.val().isInside(cq.Vector(0, center_height * 1.1, extrude_depth / 2))
        assert not above_apex, "Point above center apex should be outside the solid"
    
        print("\n[Final] All assertions PASSED ✓")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00671898/gpt_generated.stl')
