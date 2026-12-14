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
        base = 20.0          # base length in mm
        base_angle_deg = 85.0  # base angles close to 90 degrees
        extrude_depth = 10.0   # extrusion depth in mm
    
        # Compute triangle height from base angle
        # tan(base_angle) = height / (base/2)
        height = (base / 2.0) * math.tan(math.radians(base_angle_deg))
        print(f"[Params] base={base}, base_angle={base_angle_deg}°, height={height:.4f}, extrude_depth={extrude_depth}")
        print(f"[Params] Apex angle = {180 - 2*base_angle_deg:.2f}°")
    
        # Triangle vertices:
        # Bottom-left: (-base/2, 0)
        # Bottom-right: (base/2, 0)
        # Apex: (0, height)
        v1 = (-base / 2.0, 0.0)
        v2 = (base / 2.0, 0.0)
        v3 = (0.0, height)
    
        # --- Step 1: Draw the isosceles triangle sketch ---
        sketch = (
            cq.Workplane("XY")
            .moveTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        # The sketch is a 2D wire; check the wire bounding box
        wire = sketch.val()
        bb_wire = wire.BoundingBox()
        print(f"[Step 1 - Triangle Sketch] Wire BoundingBox: x={bb_wire.xlen:.4f}, y={bb_wire.ylen:.4f}, z={bb_wire.zlen:.4f}")
        print(f"[Step 1 - Triangle Sketch] Expected: xlen={base:.4f}, ylen={height:.4f}, zlen~0")
        print(f"[Step 1 - Triangle Sketch] xlen PASS" if abs(bb_wire.xlen - base) < 0.01 else f"[Step 1 - Triangle Sketch] xlen MISMATCH: got {bb_wire.xlen:.4f}, expected {base:.4f}")
        print(f"[Step 1 - Triangle Sketch] ylen PASS" if abs(bb_wire.ylen - height) < 0.01 else f"[Step 1 - Triangle Sketch] ylen MISMATCH: got {bb_wire.ylen:.4f}, expected {height:.4f}")
    
        # --- Step 2: Extrude the triangle ---
        result = sketch.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected: xlen={base:.4f}, ylen={height:.4f}, zlen={extrude_depth:.4f}")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb.xlen - base) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb.ylen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb.zlen - extrude_depth) < 0.01 else 'MISMATCH'}")
    
        # Volume of triangular prism = 0.5 * base * height * depth
        expected_vol = 0.5 * base * height * extrude_depth
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(actual_vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # Face count: triangular prism has 5 faces (2 triangular + 3 rectangular)
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 5 for triangular prism)")
        print(f"[Step 2 - Extrude] Face count {'PASS' if face_count == 5 else 'MISMATCH'}")
    
        # Edge count: triangular prism has 9 edges
        edge_count = result.edges().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected 9 for triangular prism)")
        print(f"[Step 2 - Extrude] Edge count {'PASS' if edge_count == 9 else 'MISMATCH'}")
    
        # Vertex count: triangular prism has 6 vertices
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected 6 for triangular prism)")
        print(f"[Step 2 - Extrude] Vertex count {'PASS' if vertex_count == 6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - base) < TOL, f"X extent: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Y extent: expected {height:.4f}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_depth) < TOL, f"Z extent: expected {extrude_depth}, got {bb.zlen}"
    
        # Volume check (triangular prism)
        expected_vol = 0.5 * base * height * extrude_depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Topology checks for triangular prism
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
        assert result.edges().size() == 9, \
            f"Edge count: expected 9, got {result.edges().size()}"
        assert result.vertices().size() == 6, \
            f"Vertex count: expected 6, got {result.vertices().size()}"
    
        # Check that the two triangular faces (top and bottom) are planar
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 5, \
            f"Planar face count: expected 5 (all faces of prism are planar), got {planar_faces}"
    
        # Check base angles are close to 85 degrees
        # The base is along Y=0, width=20, height~114.3
        # Verify symmetry: center of mass should be at x=0
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        assert abs(com.x) < TOL, f"Center of mass X should be 0 (symmetric), got {com.x:.4f}"
        assert abs(com.z - extrude_depth / 2.0) < TOL, \
            f"Center of mass Z should be {extrude_depth/2.0}, got {com.z:.4f}"
    
        # Verify base angle is close to 85 degrees
        actual_base_angle = math.degrees(math.atan2(height, base / 2.0))
        print(f"[Final] Computed base angle: {actual_base_angle:.4f}° (expected {base_angle_deg}°)")
        assert abs(actual_base_angle - base_angle_deg) < 0.01, \
            f"Base angle: expected {base_angle_deg}°, got {actual_base_angle:.4f}°"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670466/gpt_generated.stl')
