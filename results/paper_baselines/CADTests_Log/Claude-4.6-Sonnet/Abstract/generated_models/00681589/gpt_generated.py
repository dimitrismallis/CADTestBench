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
        outer_radius = 30.0       # outer tip radius
        base_inner_radius = 12.0  # base inner radius (between tips)
        extrude_height = 10.0     # extrusion height
        num_points = 5
    
        # Each inner valley gets a slightly different inner radius to create unique angles
        inner_radius_offsets = [0.0, 1.5, -1.0, 2.0, -0.5]  # per-point variation
    
        # --- Step 1: Compute star polygon vertices ---
        # A 5-pointed star alternates between outer tips and inner valleys
        # Total vertices = 10 (5 outer + 5 inner), alternating
        # Outer tips at angles: 90, 162, 234, 306, 378(=18) degrees (starting from top)
        # Inner valleys halfway between tips (at 54, 126, 198, 270, 342 degrees)
    
        star_points = []
        for i in range(num_points):
            # Outer tip angle (starting from top, going clockwise)
            outer_angle_deg = 90.0 - i * 72.0
            outer_angle_rad = math.radians(outer_angle_deg)
            ox = outer_radius * math.cos(outer_angle_rad)
            oy = outer_radius * math.sin(outer_angle_rad)
            star_points.append((ox, oy))
    
            # Inner valley angle (halfway to next tip, i.e., 36 degrees further clockwise)
            inner_angle_deg = outer_angle_deg - 36.0
            inner_angle_rad = math.radians(inner_angle_deg)
            # Slightly different inner radius for each valley
            ir = base_inner_radius + inner_radius_offsets[i]
            ix = ir * math.cos(inner_angle_rad)
            iy = ir * math.sin(inner_angle_rad)
            star_points.append((ix, iy))
    
        print(f"[Step 1 - Star vertices] Total points: {len(star_points)} (expected: 10)")
        for idx, pt in enumerate(star_points):
            label = "outer" if idx % 2 == 0 else "inner"
            print(f"  Point {idx} ({label}): ({pt[0]:.3f}, {pt[1]:.3f})")
    
        # Compute expected bounding box from star points
        xs = [p[0] for p in star_points]
        ys = [p[1] for p in star_points]
        expected_xlen = max(xs) - min(xs)
        expected_ylen = max(ys) - min(ys)
        print(f"[Step 1] Expected xlen from points: {expected_xlen:.3f}")
        print(f"[Step 1] Expected ylen from points: {expected_ylen:.3f}")
        print(f"[Step 1] {'PASS' if len(star_points) == 10 else 'MISMATCH: expected 10 points'}")
    
        # --- Step 2: Build the star sketch using Sketch API ---
        s = cq.Sketch()
    
        # Add all segments forming the star polygon
        n = len(star_points)
        for i in range(n):
            p1 = star_points[i]
            p2 = star_points[(i + 1) % n]
            s = s.segment(p1, p2)
    
        # Assemble the segments into a face
        s = s.assemble(tag="star_face")
    
        print(f"[Step 2 - Sketch] Sketch created with {n} segments")
        print(f"[Step 2 - Sketch] PASS - sketch assembled")
    
        # --- Step 3: Extrude the star sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_height)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"[Step 3 - Extrude] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 3 - Extrude] Expected Z height: {extrude_height}")
        print(f"[Step 3 - Extrude] Volume: {vol:.3f}")
        print(f"[Step 3 - Extrude] Face count: {face_count}")
        print(f"[Step 3 - Extrude] Edge count: {edge_count}")
        print(f"[Step 3 - Extrude] Vertex count: {vertex_count}")
    
        # A star with 10 sides extruded should have:
        # - 1 top face + 1 bottom face + 10 side faces = 12 faces
        # - 10 top edges + 10 bottom edges + 10 vertical edges = 30 edges
        # - 10 top vertices + 10 bottom vertices = 20 vertices
        print(f"[Step 3 - Extrude] Z height check: {'PASS' if abs(bb.zlen - extrude_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] Face count check: {'PASS' if face_count == 12 else f'MISMATCH: expected 12, got {face_count}'}")
        print(f"[Step 3 - Extrude] Edge count check: {'PASS' if edge_count == 30 else f'MISMATCH: expected 30, got {edge_count}'}")
        print(f"[Step 3 - Extrude] Vertex count check: {'PASS' if vertex_count == 20 else f'MISMATCH: expected 20, got {vertex_count}'}")
    
        # --- Step 4: Verify bounding box extents match computed star geometry ---
        print(f"[Step 4 - BBox] xlen={bb.xlen:.3f}, expected from points: {expected_xlen:.3f}")
        print(f"[Step 4 - BBox] ylen={bb.ylen:.3f}, expected from points: {expected_ylen:.3f}")
        print(f"[Step 4 - BBox] X range check: {'PASS' if abs(bb.xlen - expected_xlen) < 1.0 else 'MISMATCH'}")
        print(f"[Step 4 - BBox] Y range check: {'PASS' if abs(bb.ylen - expected_ylen) < 1.0 else 'MISMATCH'}")
    
        # --- Step 5: Volume sanity check ---
        inner_area = math.pi * base_inner_radius**2
        outer_area = math.pi * outer_radius**2
        print(f"[Step 5 - Volume] Actual volume: {vol:.3f}")
        print(f"[Step 5 - Volume] Inner cylinder volume (lower bound): {inner_area * extrude_height:.3f}")
        print(f"[Step 5 - Volume] Outer cylinder volume (upper bound): {outer_area * extrude_height:.3f}")
        print(f"[Step 5 - Volume] Volume in reasonable range: {'PASS' if inner_area * extrude_height < vol < outer_area * extrude_height else 'MISMATCH'}")
    
        # --- Step 6: Check top and bottom faces ---
        # Side faces have normals perpendicular to Z axis → use #Z selector
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        # #Z selects faces whose normal is perpendicular to Z (i.e., side faces)
        side_faces = result.faces("#Z").size()
        print(f"[Step 6 - Faces] Top faces (>Z): {top_faces} (expected: 1)")
        print(f"[Step 6 - Faces] Bottom faces (<Z): {bot_faces} (expected: 1)")
        print(f"[Step 6 - Faces] Side faces (#Z): {side_faces} (expected: 10)")
        print(f"[Step 6 - Faces] Top face check: {'PASS' if top_faces == 1 else 'MISMATCH'}")
        print(f"[Step 6 - Faces] Bottom face check: {'PASS' if bot_faces == 1 else 'MISMATCH'}")
        print(f"[Step 6 - Faces] Side face check: {'PASS' if side_faces == 10 else 'MISMATCH'}")
    
        # --- Step 7: Verify center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 7 - CoM] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        print(f"[Step 7 - CoM] Expected Z center: {extrude_height/2:.3f}")
        print(f"[Step 7 - CoM] Z center check: {'PASS' if abs(com.z - extrude_height/2) < 0.5 else 'MISMATCH'}")
    
        # --- Step 8: Verify each outer tip is on the boundary ---
        print(f"[Step 8 - Tips] Checking outer tips are on/near boundary...")
        for i in range(num_points):
            tip = star_points[i * 2]  # outer tips are at even indices
            # Point just inside the tip should be inside the solid
            scale = 0.95
            inside_pt = (tip[0] * scale, tip[1] * scale, extrude_height / 2)
            is_in = result.val().isInside(inside_pt)
            print(f"  Tip {i} at ({tip[0]:.2f}, {tip[1]:.2f}): point at 95% scale inside={is_in} {'PASS' if is_in else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box Z height
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.zlen - extrude_height) < TOL, \
            f"Z height: expected {extrude_height}, got {bb_final.zlen}"
    
        # Bounding box X and Y should match computed star geometry
        assert abs(bb_final.xlen - expected_xlen) < 1.0, \
            f"X extent: expected ~{expected_xlen:.3f}, got {bb_final.xlen:.3f}"
        assert abs(bb_final.ylen - expected_ylen) < 1.0, \
            f"Y extent: expected ~{expected_ylen:.3f}, got {bb_final.ylen:.3f}"
    
        # Face count: 1 top + 1 bottom + 10 sides = 12
        assert result.faces().size() == 12, \
            f"Face count: expected 12, got {result.faces().size()}"
    
        # Edge count: 10 top + 10 bottom + 10 vertical = 30
        assert result.edges().size() == 30, \
            f"Edge count: expected 30, got {result.edges().size()}"
    
        # Vertex count: 10 top + 10 bottom = 20
        assert result.vertices().size() == 20, \
            f"Vertex count: expected 20, got {result.vertices().size()}"
    
        # Volume must be positive and within physical bounds
        vol_final = result.val().Volume()
        assert vol_final > 0, f"Volume must be positive, got {vol_final}"
        assert vol_final < math.pi * outer_radius**2 * extrude_height, \
            f"Volume exceeds outer cylinder: {vol_final} >= {math.pi * outer_radius**2 * extrude_height}"
        assert vol_final > math.pi * base_inner_radius**2 * extrude_height, \
            f"Volume less than inner cylinder: {vol_final} <= {math.pi * base_inner_radius**2 * extrude_height}"
    
        # Top and bottom faces at correct Z positions
        assert abs(bb_final.zmax - extrude_height) < TOL, \
            f"Top Z: expected {extrude_height}, got {bb_final.zmax}"
        assert abs(bb_final.zmin - 0.0) < TOL, \
            f"Bottom Z: expected 0.0, got {bb_final.zmin}"
    
        # Center of mass Z should be at half height
        com_final = cq.Shape.centerOfMass(result.val())
        assert abs(com_final.z - extrude_height / 2) < 0.5, \
            f"CoM Z: expected {extrude_height/2}, got {com_final.z}"
    
        # Side faces: 10 faces with normals perpendicular to Z
        assert result.faces("#Z").size() == 10, \
            f"Side face count: expected 10, got {result.faces('#Z').size()}"
    
        # The solid should contain the origin at mid-height (center of star)
        assert result.val().isInside((0, 0, extrude_height / 2)), \
            "Origin at mid-height should be inside the star solid"
    
        # The solid should NOT contain a point far outside the star
        assert not result.val().isInside((outer_radius * 2, 0, extrude_height / 2)), \
            "Point far outside star should not be inside the solid"
    
        # Each outer tip (at 95% scale) should be inside the solid
        for i in range(num_points):
            tip = star_points[i * 2]
            scale = 0.95
            inside_pt = (tip[0] * scale, tip[1] * scale, extrude_height / 2)
            assert result.val().isInside(inside_pt), \
                f"Tip {i} at 95% scale ({inside_pt[0]:.2f}, {inside_pt[1]:.2f}) should be inside solid"
    
        print("\n[Final Verification] All assertions PASSED!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681589/gpt_generated.stl')
