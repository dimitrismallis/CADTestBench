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
        rect_width = 0.477273    # length of rectangle base (bottom of pentagon)
        rect_height = 0.2727275  # height of lower part
        tri_base = 0.204545      # base of triangle (top part)
        extrude_depth = 0.75     # width of prism (extrusion depth)
    
        # Triangle height: equilateral triangle
        tri_height = tri_base * math.sqrt(3) / 2
        total_height = rect_height + tri_height
    
        print(f"[Params] rect_width={rect_width}, rect_height={rect_height}")
        print(f"[Params] tri_base={tri_base}, tri_height={tri_height:.6f}")
        print(f"[Params] extrude_depth={extrude_depth}")
        print(f"[Params] total pentagon height = {total_height:.6f}")
    
        # --- Step 1: Define pentagon vertices ---
        half_rect = rect_width / 2
        half_tri  = tri_base / 2
    
        # Vertices (counter-clockwise from bottom-left):
        v1 = (-half_rect, 0)           # bottom-left
        v2 = ( half_rect, 0)           # bottom-right
        v3 = ( half_tri,  rect_height) # top-right of lower part / right of triangle base
        v4 = ( 0,         total_height) # apex
        v5 = (-half_tri,  rect_height) # top-left of lower part / left of triangle base
    
        print(f"[Step 1] Pentagon vertices:")
        print(f"  v1={v1}")
        print(f"  v2={v2}")
        print(f"  v3={v3}")
        print(f"  v4={v4}")
        print(f"  v5={v5}")
    
        # Shoelace formula for cross-section area
        verts = [v1, v2, v3, v4, v5]
        n = len(verts)
        area = 0
        for i in range(n):
            j = (i + 1) % n
            area += verts[i][0] * verts[j][1]
            area -= verts[j][0] * verts[i][1]
        area = abs(area) / 2
        expected_vol = area * extrude_depth
    
        print(f"[Step 1] Cross-section area (shoelace) = {area:.6f}")
        print(f"[Step 1] Expected volume = {expected_vol:.6f}")
    
        # --- Step 2: Build the 2D pentagon profile using polyline ---
        # Use a list of points with polyline for cleaner wire creation
        points = [v1, v2, v3, v4, v5]
    
        pentagon_profile = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
        )
    
        # --- Debug: Step 2 ---
        wire_vals = pentagon_profile.vals()
        print(f"[Step 2 - Profile] Number of items on stack: {len(wire_vals)}")
        print(f"[Step 2 - Profile] Item type: {type(wire_vals[0])}")
    
        # Check wire edges
        wire_obj = wire_vals[0]
        edges = wire_obj.Edges()
        print(f"[Step 2 - Profile] Number of edges in wire: {len(edges)} (expected 5)")
    
        # --- Step 3: Extrude the pentagon profile ---
        result = pentagon_profile.extrude(extrude_depth)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
    
        print(f"[Step 3 - Extrude] BoundingBox:")
        print(f"  xlen={bb.xlen:.6f} (expected ~{rect_width:.6f})")
        print(f"  ylen={bb.ylen:.6f} (expected ~{total_height:.6f})")
        print(f"  zlen={bb.zlen:.6f} (expected ~{extrude_depth:.6f})")
        print(f"[Step 3 - Extrude] Volume: {vol:.6f} (expected {expected_vol:.6f})")
        print(f"[Step 3 - Extrude] Face count: {face_count} (expected 7 for pentagonal prism)")
        print(f"[Step 3 - Extrude] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] BBox X: {'PASS' if abs(bb.xlen - rect_width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] BBox Y: {'PASS' if abs(bb.ylen - total_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] BBox Z: {'PASS' if abs(bb.zlen - extrude_depth) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] Face count: {'PASS' if face_count == 7 else f'MISMATCH (expected 7, got {face_count})'}")
    
        # Cross-section from actual volume
        actual_area = vol / extrude_depth
        print(f"[Step 3 - Extrude] Actual cross-section area: {actual_area:.6f} (expected {area:.6f})")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - rect_width) < TOL, \
            f"BBox X: expected {rect_width}, got {bb.xlen}"
        assert abs(bb.ylen - total_height) < TOL, \
            f"BBox Y: expected {total_height:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"BBox Z: expected {extrude_depth}, got {bb.zlen}"
    
        # Volume check using shoelace area
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {vol:.6f}"
    
        # Face count: pentagonal prism has 7 faces (2 pentagons + 5 rectangles)
        face_count = result.faces().size()
        assert face_count == 7, \
            f"Face count: expected 7, got {face_count}"
    
        # Planar faces: all 7 faces of a pentagonal prism are planar
        planar_count = result.faces("%Plane").size()
        assert planar_count == 7, \
            f"Planar face count: expected 7, got {planar_count}"
    
        # Check the shape contains the center of the lower region
        center_lower = cq.Vector(0, rect_height / 2, extrude_depth / 2)
        assert result.val().isInside(center_lower), \
            f"Center of lower region {center_lower} should be inside the solid"
    
        # Check the apex region is inside
        apex_inside = cq.Vector(0, rect_height + tri_height * 0.5, extrude_depth / 2)
        assert result.val().isInside(apex_inside), \
            f"Apex region {apex_inside} should be inside the solid"
    
        # Check a point above the apex is NOT inside
        above_apex = cq.Vector(0, total_height + 0.1, extrude_depth / 2)
        assert not result.val().isInside(above_apex), \
            f"Point above apex {above_apex} should be OUTSIDE the solid"
    
        # Check a point outside the bottom rectangle (to the side) is NOT inside
        outside_side = cq.Vector(half_rect + 0.05, rect_height / 2, extrude_depth / 2)
        assert not result.val().isInside(outside_side), \
            f"Point outside side {outside_side} should be OUTSIDE the solid"
    
        # Check that the bottom face spans rect_width in X
        bottom_y_face = result.faces("<Y")
        bb_bottom = bottom_y_face.val().BoundingBox()
        assert abs(bb_bottom.xlen - rect_width) < TOL, \
            f"Bottom face X width: expected {rect_width}, got {bb_bottom.xlen}"
    
        print("\n[Final Verification] All assertions PASSED!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670105/gpt_generated.stl')
