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
        rect_w = 80.0    # full rectangle width
        rect_h = 60.0    # full rectangle height
        cut_x  = 20.0    # horizontal cut distance from corner
        cut_y  = 20.0    # vertical cut distance from corner
        extrude_h = 5.0  # extrusion height
    
        # Derived half-dimensions
        hx = rect_w / 2   # 40
        hy = rect_h / 2   # 30
    
        # --- Step 1: Define the 6 vertices of the irregular hexagon ---
        # Starting bottom-left, going clockwise:
        # 1. (-hx, -hy)  bottom-left
        # 2. ( hx, -hy)  bottom-right
        # 3. ( hx,  hy - cut_y)  right side, start of top-right cut
        # 4. ( hx - cut_x,  hy)  top, end of top-right cut
        # 5. (-hx + cut_x,  hy)  top, start of top-left cut
        # 6. (-hx,  hy - cut_y)  left side, end of top-left cut
    
        v1 = (-hx,          -hy)
        v2 = ( hx,          -hy)
        v3 = ( hx,           hy - cut_y)
        v4 = ( hx - cut_x,  hy)
        v5 = (-hx + cut_x,  hy)
        v6 = (-hx,           hy - cut_y)
    
        print(f"[Step 1 - Vertices] v1={v1}, v2={v2}, v3={v3}")
        print(f"[Step 1 - Vertices] v4={v4}, v5={v5}, v6={v6}")
        print(f"[Step 1 - Vertices] Expected: 6 vertices forming irregular hexagon")
    
        # --- Step 2: Build the 2D hexagonal wire using lineTo ---
        hex_wire = (
            cq.Workplane("XY")
            .moveTo(*v1)
            .lineTo(*v2)
            .lineTo(*v3)
            .lineTo(*v4)
            .lineTo(*v5)
            .lineTo(*v6)
            .close()
        )
    
        # --- Debug: Step 2 ---
        wire_bb = hex_wire.val().BoundingBox()
        print(f"[Step 2 - Wire] BoundingBox: x={wire_bb.xlen:.2f}, y={wire_bb.ylen:.2f}, z={wire_bb.zlen:.2f}")
        print(f"[Step 2 - Wire] Expected xlen={rect_w:.2f}, ylen={rect_h:.2f}, zlen=0.00")
        print(f"[Step 2 - Wire] xlen PASS" if abs(wire_bb.xlen - rect_w) < 0.01 else f"[Step 2 - Wire] xlen MISMATCH: got {wire_bb.xlen:.2f}")
        print(f"[Step 2 - Wire] ylen PASS" if abs(wire_bb.ylen - rect_h) < 0.01 else f"[Step 2 - Wire] ylen MISMATCH: got {wire_bb.ylen:.2f}")
        # Count edges in the wire
        edge_count = hex_wire.edges().size()
        print(f"[Step 2 - Wire] Edge count: {edge_count} (expected 6 for hexagon)")
        print(f"[Step 2 - Wire] Edge count {'PASS' if edge_count == 6 else 'MISMATCH'}")
    
        # --- Step 3: Extrude the hexagonal profile ---
        result = hex_wire.extrude(extrude_h)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Extrude] Expected: x={rect_w:.2f}, y={rect_h:.2f}, z={extrude_h:.2f}")
        print(f"[Step 3 - Extrude] xlen {'PASS' if abs(bb.xlen - rect_w) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] ylen {'PASS' if abs(bb.ylen - rect_h) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Extrude] zlen {'PASS' if abs(bb.zlen - extrude_h) < 0.01 else 'MISMATCH'}")
    
        vol = result.val().Volume()
        # Area of hexagon = rect area - 2 corner triangles
        # Each corner triangle: legs = cut_x, cut_y → area = 0.5 * cut_x * cut_y
        hex_area = rect_w * rect_h - 2 * (0.5 * cut_x * cut_y)
        expected_vol = hex_area * extrude_h
        print(f"[Step 3 - Extrude] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 3 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.5 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        # Hexagonal prism: 6 side faces + 1 top + 1 bottom = 8 faces
        print(f"[Step 3 - Extrude] Face count: {face_count} (expected 8)")
        print(f"[Step 3 - Extrude] Face count {'PASS' if face_count == 8 else 'MISMATCH'}")
    
        edge_count_3d = result.edges().size()
        # Hexagonal prism: 6 top + 6 bottom + 6 vertical = 18 edges
        print(f"[Step 3 - Extrude] Edge count: {edge_count_3d} (expected 18)")
        print(f"[Step 3 - Extrude] Edge count {'PASS' if edge_count_3d == 18 else 'MISMATCH'}")
    
        vertex_count = result.vertices().size()
        # Hexagonal prism: 6 top + 6 bottom = 12 vertices
        print(f"[Step 3 - Extrude] Vertex count: {vertex_count} (expected 12)")
        print(f"[Step 3 - Extrude] Vertex count {'PASS' if vertex_count == 12 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - rect_w) < TOL, f"X extent: expected {rect_w}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - rect_h) < TOL, f"Y extent: expected {rect_h}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Z extent: expected {extrude_h}, got {bb.zlen:.4f}"
    
        # Volume
        hex_area = rect_w * rect_h - 2 * (0.5 * cut_x * cut_y)
        expected_vol = hex_area * extrude_h
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 6 side faces + top + bottom = 8
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # Edge count: 6 top + 6 bottom + 6 vertical = 18
        assert result.edges().size() == 18, \
            f"Edge count: expected 18, got {result.edges().size()}"
    
        # Vertex count: 6 top + 6 bottom = 12
        assert result.vertices().size() == 12, \
            f"Vertex count: expected 12, got {result.vertices().size()}"
    
        # Top and bottom faces exist (planar, at z=0 and z=extrude_h)
        top_face = result.faces(">Z")
        assert top_face.size() == 1, f"Top face count: expected 1, got {top_face.size()}"
        bot_face = result.faces("<Z")
        assert bot_face.size() == 1, f"Bottom face count: expected 1, got {bot_face.size()}"
    
        # All faces are planar (no cylinders in a hexagonal prism)
        assert result.faces("%Plane").size() == 8, \
            f"Planar face count: expected 8, got {result.faces('%Plane').size()}"
    
        # Center of mass should be near (0, 0, extrude_h/2)
        # The hexagon is symmetric about x=0 but slightly asymmetric in y
        # (top is cut, bottom is full) so CoM y is slightly below 0
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        assert abs(com.x) < TOL, f"CoM X: expected ~0, got {com.x:.4f}"
        assert abs(com.z - extrude_h / 2) < TOL, f"CoM Z: expected {extrude_h/2:.2f}, got {com.z:.4f}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681547/gpt_generated.stl')
