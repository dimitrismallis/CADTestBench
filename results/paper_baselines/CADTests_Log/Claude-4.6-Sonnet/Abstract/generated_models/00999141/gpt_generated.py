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
        base_angle_deg = 70.0          # base angle in degrees
        bottom_base = 80.0             # length of bottom base (mm)
        height = 40.0                  # height of trapezoid (mm)
        extrude_depth = 5.0            # extrusion thickness (mm)
    
        # Derived geometry
        # tan(base_angle) = height / d  =>  d = height / tan(base_angle)
        d = height / math.tan(math.radians(base_angle_deg))
        top_base = bottom_base - 2 * d
    
        print(f"[Params] base_angle={base_angle_deg}°, bottom_base={bottom_base}, height={height}")
        print(f"[Params] d (half-difference of bases) = {d:.4f}")
        print(f"[Params] top_base = {top_base:.4f}")
        print(f"[Params] Expected actual base angle = {math.degrees(math.atan2(height, d)):.2f}°")
    
        # Trapezoid vertices (centered at origin):
        # Bottom base centered on X axis at y = -height/2
        # Top base centered on X axis at y = +height/2
        bx = bottom_base / 2.0   # half bottom base
        tx = top_base / 2.0      # half top base
        hy = height / 2.0        # half height
    
        # Vertices (counter-clockwise):
        # BL = (-bx, -hy), BR = (+bx, -hy), TR = (+tx, +hy), TL = (-tx, +hy)
        BL = (-bx, -hy)
        BR = ( bx, -hy)
        TR = ( tx,  hy)
        TL = (-tx,  hy)
    
        print(f"[Params] Vertices: BL={BL}, BR={BR}, TR={TR}, TL={TL}")
    
        # --- Step 1: Build the trapezoid sketch ---
        sketch = (
            cq.Sketch()
            .segment(BL, BR)   # bottom edge
            .segment(BR, TR)   # right leg
            .segment(TR, TL)   # top edge
            .segment(TL, BL)   # left leg
            .assemble(tag="face")
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Sketch created successfully")
        # We can't easily query sketch geometry directly, so we'll check after extrusion
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"[Step 2 - Extrude] BoundingBox: xlen={bb.xlen:.4f}, ylen={bb.ylen:.4f}, zlen={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected xlen={bottom_base:.4f}, ylen={height:.4f}, zlen={extrude_depth:.4f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.4f}")
    
        # Approximate volume: trapezoid area * depth
        trap_area = 0.5 * (bottom_base + top_base) * height
        expected_vol = trap_area * extrude_depth
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.4f} (trap_area={trap_area:.4f})")
        print(f"[Step 2 - Extrude] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 6 for a prism with 4 sides)")
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected 12 for a prism with 4 sides)")
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected 8 for a prism with 4 sides)")
    
        # Check bounding box
        print(f"[Step 2 - Extrude] xlen match: {'PASS' if abs(bb.xlen - bottom_base) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen match: {'PASS' if abs(bb.ylen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen match: {'PASS' if abs(bb.zlen - extrude_depth) < 0.01 else 'MISMATCH'}")
    
        # Check symmetry: center of mass should be at x=0 (isosceles)
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Extrude] Symmetry (x~0): {'PASS' if abs(com.x) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] z center (~{extrude_depth/2:.2f}): {'PASS' if abs(com.z - extrude_depth/2) < 0.01 else 'MISMATCH'}")
    
        # Check cylindrical faces (should be 0 — no holes)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected 0)")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - bottom_base) < TOL, \
            f"X extent: expected {bottom_base}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - height) < TOL, \
            f"Y extent: expected {height}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth}, got {bb.zlen:.4f}"
    
        # Volume
        trap_area = 0.5 * (bottom_base + top_base) * height
        expected_vol = trap_area * extrude_depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: 6 faces (top, bottom, 4 sides)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Edge count: 12 edges (4 top + 4 bottom + 4 vertical)
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: 8
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # No cylindrical faces
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Symmetry: center of mass x should be ~0 (isosceles)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X: expected ~0 (isosceles symmetry), got {com.x:.4f}"
    
        # z center of mass should be at half the extrusion depth
        assert abs(com.z - extrude_depth / 2.0) < TOL, \
            f"Center of mass Z: expected {extrude_depth/2:.4f}, got {com.z:.4f}"
    
        # Top face should be smaller than bottom face (trapezoid property)
        top_face_area = result.faces(">Z").val().Area()
        bottom_face_area = result.faces("<Z").val().Area()
        assert top_face_area > 0, f"Top face area should be positive, got {top_face_area}"
        assert bottom_face_area > 0, f"Bottom face area should be positive, got {bottom_face_area}"
        assert abs(top_face_area - bottom_face_area) < TOL, \
            f"Top and bottom face areas should be equal (same trapezoid): top={top_face_area:.4f}, bottom={bottom_face_area:.4f}"
        assert abs(top_face_area - trap_area) / trap_area < 0.01, \
            f"Face area: expected {trap_area:.4f}, got {top_face_area:.4f}"
    
        print("\n[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00999141/gpt_generated.stl')
