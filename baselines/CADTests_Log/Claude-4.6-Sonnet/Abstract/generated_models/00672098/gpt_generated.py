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
        outer_width   = 40.0   # total width of U
        outer_height  = 30.0   # total height of U
        wall_thick    = 10.0   # left/right arm thickness
        base_thick    = 10.0   # bottom bar thickness
        extrude_depth =  5.0   # extrusion depth (small amount)
    
        # Derived
        half_w       = outer_width  / 2.0   # 20
        half_h       = outer_height / 2.0   # 15
        inner_half_w = half_w - wall_thick  # 10  (inner notch half-width)
        inner_top_y  = half_h               # 15  (notch opens at top)
        inner_bot_y  = -half_h + base_thick # -5  (notch bottom = base thickness from bottom)
    
        # --- Step 1: Draw the U-shaped 2D profile ---
        # 8 vertices traced counter-clockwise:
        #   (-20,-15) → (20,-15) → (20,15) → (10,15) → (10,-5) → (-10,-5) → (-10,15) → (-20,15) → close
        # This gives 8 line segments → 8 side faces after extrusion + 2 flat faces = 10 total
        u_profile = (
            cq.Workplane("XY")
            .moveTo(-half_w, -half_h)            # bottom-left corner
            .lineTo( half_w, -half_h)            # bottom-right corner
            .lineTo( half_w,  half_h)            # top-right corner
            .lineTo( inner_half_w,  half_h)      # inner top-right
            .lineTo( inner_half_w,  inner_bot_y) # inner bottom-right
            .lineTo(-inner_half_w,  inner_bot_y) # inner bottom-left
            .lineTo(-inner_half_w,  half_h)      # inner top-left
            .lineTo(-half_w,  half_h)            # top-left corner
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = u_profile.val()
        print(f"[Step 1 - U Profile Wire] Type: {type(wire)}")
        bb = wire.BoundingBox()
        print(f"[Step 1 - U Profile Wire] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - U Profile Wire] Expected: xlen=40, ylen=30, zlen~0")
        print(f"[Step 1 - U Profile Wire] {'PASS' if abs(bb.xlen - 40) < 0.1 and abs(bb.ylen - 30) < 0.1 else 'MISMATCH: wire dimensions wrong'}")
    
        # --- Step 2: Extrude the U-shaped profile ---
        result = u_profile.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen=40, ylen=30, zlen={extrude_depth}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb2.xlen - 40) < 0.1 and abs(bb2.ylen - 30) < 0.1 and abs(bb2.zlen - extrude_depth) < 0.1 else 'MISMATCH: extrude dimensions wrong'}")
    
        # Volume check: U-shape area = outer_rect - inner_notch
        outer_area   = outer_width * outer_height                        # 40 * 30 = 1200
        inner_area   = (2 * inner_half_w) * (inner_top_y - inner_bot_y) # 20 * 20 = 400
        u_area       = outer_area - inner_area                           # 800
        expected_vol = u_area * extrude_depth                            # 800 * 5 = 4000
        actual_vol   = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] {'PASS' if abs(actual_vol - expected_vol) < 1.0 else 'MISMATCH: volume wrong'}")
    
        # Face count reasoning:
        #   The U profile has 8 line segments → 8 rectangular side faces
        #   + 1 bottom face + 1 top face = 10 faces total
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 10)")
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 10 else 'MISMATCH: face count wrong'}")
    
        edge_count = result.edges().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected: 24 = 8 top + 8 bottom + 8 vertical)")
        print(f"[Step 2 - Extrude] {'PASS' if edge_count == 24 else 'MISMATCH: edge count wrong'}")
    
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected: 16 = 8 top + 8 bottom)")
        print(f"[Step 2 - Extrude] {'PASS' if vertex_count == 16 else 'MISMATCH: vertex count wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - outer_width) < TOL, \
            f"X extent: expected {outer_width}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - outer_height) < TOL, \
            f"Y extent: expected {outer_height}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - extrude_depth) < TOL, \
            f"Z extent (extrude depth): expected {extrude_depth}, got {bb_final.zlen:.4f}"
    
        # Volume
        outer_area   = outer_width * outer_height
        inner_area   = (2 * inner_half_w) * (inner_top_y - inner_bot_y)
        u_area       = outer_area - inner_area
        expected_vol = u_area * extrude_depth
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 8 side faces + 1 top + 1 bottom = 10
        assert result.faces().size() == 10, \
            f"Face count: expected 10, got {result.faces().size()}"
    
        # Edge count: 8 top + 8 bottom + 8 vertical = 24
        assert result.edges().size() == 24, \
            f"Edge count: expected 24, got {result.edges().size()}"
    
        # Vertex count: 8 top + 8 bottom = 16
        assert result.vertices().size() == 16, \
            f"Vertex count: expected 16, got {result.vertices().size()}"
    
        # Top and bottom faces exist
        assert result.faces(">Z").size() >= 1, "No top face found"
        assert result.faces("<Z").size() >= 1, "No bottom face found"
    
        # All faces are planar (no cylinders in a rectangular U)
        assert result.faces("%Plane").size() == 10, \
            f"All faces should be planar: expected 10, got {result.faces('%Plane').size()}"
    
        # The solid is a single connected body
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Center of mass: x=0 (symmetric left-right), z=extrude_depth/2 (symmetric top-bottom)
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: x={com.x:.4f}, y={com.y:.4f}, z={com.z:.4f}")
        assert abs(com.x) < TOL, \
            f"CoM X should be ~0 (symmetric), got {com.x:.4f}"
        assert abs(com.z - extrude_depth / 2.0) < TOL, \
            f"CoM Z should be ~{extrude_depth/2.0}, got {com.z:.4f}"
    
        # Check that the notch opening is actually open (point inside notch gap is outside solid)
        notch_test_point = cq.Vector(0, 10, extrude_depth / 2.0)
        is_inside = result.val().isInside(notch_test_point)
        print(f"[Final] Point in notch {(notch_test_point.x, notch_test_point.y, notch_test_point.z)} isInside: {is_inside} (expected: False)")
        assert not is_inside, \
            f"Notch point should be OUTSIDE the solid, but isInside returned True"
    
        # Check that a point in the solid body (left arm) is inside
        arm_test_point = cq.Vector(-15, 0, extrude_depth / 2.0)
        is_arm_inside = result.val().isInside(arm_test_point)
        print(f"[Final] Point in left arm {(arm_test_point.x, arm_test_point.y, arm_test_point.z)} isInside: {is_arm_inside} (expected: True)")
        assert is_arm_inside, \
            f"Left arm point should be INSIDE the solid, but isInside returned False"
    
        # Check that a point in the bottom bar is inside
        base_test_point = cq.Vector(0, -10, extrude_depth / 2.0)
        is_base_inside = result.val().isInside(base_test_point)
        print(f"[Final] Point in base bar {(base_test_point.x, base_test_point.y, base_test_point.z)} isInside: {is_base_inside} (expected: True)")
        assert is_base_inside, \
            f"Base bar point should be INSIDE the solid, but isInside returned False"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00672098/gpt_generated.stl')
