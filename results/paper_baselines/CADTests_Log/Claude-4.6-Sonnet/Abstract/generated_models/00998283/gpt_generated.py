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
        bottom_base = 60.0   # width of bottom base
        top_base    = 30.0   # width of top base (shorter, centered)
        trap_height = 40.0   # height of the trapezoid cross-section
        extrude_len = 150.0  # length of the prism (large extrusion)
    
        # Derived coordinates for isosceles trapezoid (centered at origin)
        b_half = bottom_base / 2.0   # 30
        t_half = top_base / 2.0      # 15
        y_bot  = -trap_height / 2.0  # -20
        y_top  =  trap_height / 2.0  # +20
    
        # --- Step 1: Create the 2D isosceles trapezoid profile ---
        # Vertices (CCW):
        #   BL = (-30, -20), BR = (30, -20), TR = (15, 20), TL = (-15, 20)
        profile = (
            cq.Workplane("XY")
            .moveTo(-b_half, y_bot)          # BL
            .lineTo( b_half, y_bot)          # BR
            .lineTo( t_half, y_top)          # TR
            .lineTo(-t_half, y_top)          # TL
            .close()                          # back to BL
        )
    
        # --- Debug: Step 1 ---
        wires = profile.wires().size()
        print(f"[Step 1 - Trapezoid sketch] Wire count: {wires} (expected: 1)")
        print(f"[Step 1 - Trapezoid sketch] {'PASS' if wires == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the trapezoid profile ---
        result = profile.extrude(extrude_len)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected:    x={bottom_base:.2f}, y={trap_height:.2f}, z={extrude_len:.2f}")
        print(f"[Step 2 - Extrude] xlen match: {'PASS' if abs(bb.xlen - bottom_base) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen match: {'PASS' if abs(bb.ylen - trap_height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen match: {'PASS' if abs(bb.zlen - extrude_len) < 0.01 else 'MISMATCH'}")
    
        # Volume of trapezoid prism = 0.5*(b1+b2)*h * length
        trap_area    = 0.5 * (bottom_base + top_base) * trap_height
        expected_vol = trap_area * extrude_len
        actual_vol   = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # Face count: 2 trapezoidal end faces + 4 side faces = 6 total
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6)")
        print(f"[Step 2 - Extrude] Face count match: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # Edge count: 4 edges on each end cap + 4 longitudinal edges = 12 total
        edge_count = result.edges().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected: 12)")
        print(f"[Step 2 - Extrude] Edge count match: {'PASS' if edge_count == 12 else 'MISMATCH'}")
    
        # Vertex count: 4 on each end = 8 total
        vert_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Vertex count: {vert_count} (expected: 8)")
        print(f"[Step 2 - Extrude] Vertex count match: {'PASS' if vert_count == 8 else 'MISMATCH'}")
    
        # Check planarity: all 6 faces should be planar
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 6)")
        print(f"[Step 2 - Extrude] Planar faces match: {'PASS' if planar_faces == 6 else 'MISMATCH'}")
    
        # Check symmetry: center of mass should be at x=0, y=centroid_y, z=extrude_len/2
        # Centroid y of trapezoid = h/3 * (b1 + 2*b2)/(b1+b2) measured from bottom
        # With bottom at y_bot=-20, centroid_y = y_bot + h/3*(b1+2*b2)/(b1+b2)
        centroid_y_local = (trap_height / 3.0) * (bottom_base + 2 * top_base) / (bottom_base + top_base)
        centroid_y = y_bot + centroid_y_local
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        print(f"[Step 2 - Extrude] Expected CoM:   (0.000, {centroid_y:.3f}, {extrude_len/2:.3f})")
        print(f"[Step 2 - Extrude] CoM x match: {'PASS' if abs(com.x) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] CoM y match: {'PASS' if abs(com.y - centroid_y) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] CoM z match: {'PASS' if abs(com.z - extrude_len/2) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - bottom_base) < TOL, \
            f"X extent: expected {bottom_base}, got {bb.xlen}"
        assert abs(bb.ylen - trap_height) < TOL, \
            f"Y extent: expected {trap_height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_len) < TOL, \
            f"Z extent (extrusion length): expected {extrude_len}, got {bb.zlen}"
    
        # Volume
        trap_area    = 0.5 * (bottom_base + top_base) * trap_height
        expected_vol = trap_area * extrude_len
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Topology
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces planar (no curved surfaces)
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Symmetry: CoM x should be 0 (isosceles = symmetric about YZ plane)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"CoM x (symmetry): expected 0, got {com.x}"
    
        # CoM z should be at extrude_len/2
        assert abs(com.z - extrude_len / 2.0) < TOL, \
            f"CoM z: expected {extrude_len/2:.2f}, got {com.z:.4f}"
    
        # CoM y should match trapezoid centroid
        centroid_y_local = (trap_height / 3.0) * (bottom_base + 2 * top_base) / (bottom_base + top_base)
        centroid_y = y_bot + centroid_y_local
        assert abs(com.y - centroid_y) < TOL, \
            f"CoM y: expected {centroid_y:.4f}, got {com.y:.4f}"
    
        # Isosceles check: top face width = top_base, bottom face width = bottom_base
        top_face_bb    = result.faces(">Y").val().BoundingBox()
        bottom_face_bb = result.faces("<Y").val().BoundingBox()
        assert abs(top_face_bb.xlen - top_base) < TOL, \
            f"Top face width: expected {top_base}, got {top_face_bb.xlen}"
        assert abs(bottom_face_bb.xlen - bottom_base) < TOL, \
            f"Bottom face width: expected {bottom_base}, got {bottom_face_bb.xlen}"
    
        # Both end caps should have the same area = trap_area
        end_cap_1 = result.faces(">Z").val().Area()
        end_cap_2 = result.faces("<Z").val().Area()
        assert abs(end_cap_1 - trap_area) / trap_area < 0.01, \
            f"End cap 1 area: expected {trap_area:.2f}, got {end_cap_1:.2f}"
        assert abs(end_cap_2 - trap_area) / trap_area < 0.01, \
            f"End cap 2 area: expected {trap_area:.2f}, got {end_cap_2:.2f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998283/gpt_generated.stl')
