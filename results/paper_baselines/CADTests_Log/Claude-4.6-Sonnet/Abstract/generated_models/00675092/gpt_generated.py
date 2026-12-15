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
        leg_x = 10.0      # length of horizontal leg
        leg_y = 10.0      # length of vertical leg
        extrude_h = 2.0   # marginal extrusion height
    
        # --- Step 1: Draw the right triangle profile on XY plane ---
        # Vertices: (0,0), (leg_x, 0), (0, leg_y)
        # Right angle at origin
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(leg_x, 0)
            .lineTo(0, leg_y)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = result.size()
        print(f"[Step 1 - Triangle sketch] Wire/items on stack: {wire_count}")
        print(f"[Step 1 - Triangle sketch] Expected: 1 closed wire")
        print(f"[Step 1 - Triangle sketch] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 item on stack'}")
    
        # --- Step 2: Extrude the triangle marginally ---
        result = result.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.5 * leg_x * leg_y * extrude_h  # = 100.0
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected BBox: x={leg_x:.1f}, y={leg_y:.1f}, z={extrude_h:.1f}")
        print(f"[Step 2 - Extrude] BBox PASS: {abs(bb.xlen - leg_x) < 0.01 and abs(bb.ylen - leg_y) < 0.01 and abs(bb.zlen - extrude_h) < 0.01}")
    
        print(f"[Step 2 - Extrude] Volume: {vol:.4f}")
        print(f"[Step 2 - Extrude] Expected Volume: {expected_vol:.4f}")
        print(f"[Step 2 - Extrude] Volume PASS: {abs(vol - expected_vol) < 0.1}")
    
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 5: 2 triangular + 3 rectangular)")
        print(f"[Step 2 - Extrude] Face PASS: {'PASS' if face_count == 5 else 'MISMATCH'}")
    
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected 9: 3 bottom + 3 top + 3 vertical)")
        print(f"[Step 2 - Extrude] Edge PASS: {'PASS' if edge_count == 9 else 'MISMATCH'}")
    
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected 6)")
        print(f"[Step 2 - Extrude] Vertex PASS: {'PASS' if vertex_count == 6 else 'MISMATCH'}")
    
        # Check planar faces (all 5 should be planar for a triangular prism)
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected 5)")
        print(f"[Step 2 - Extrude] Planar PASS: {'PASS' if planar_faces == 5 else 'MISMATCH'}")
    
        # Check bottom face at z=0 and top face at z=extrude_h
        bottom_face_z = result.faces("<Z").val().Center().z
        top_face_z = result.faces(">Z").val().Center().z
        print(f"[Step 2 - Extrude] Bottom face center Z: {bottom_face_z:.4f} (expected 0.0)")
        print(f"[Step 2 - Extrude] Top face center Z: {top_face_z:.4f} (expected {extrude_h:.1f})")
        print(f"[Step 2 - Extrude] Z faces PASS: {'PASS' if abs(bottom_face_z) < 0.01 and abs(top_face_z - extrude_h) < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - leg_x) < TOL, f"BBox X: expected {leg_x}, got {bb.xlen}"
        assert abs(bb.ylen - leg_y) < TOL, f"BBox Y: expected {leg_y}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"BBox Z: expected {extrude_h}, got {bb.zlen}"
    
        # Volume
        vol = result.val().Volume()
        expected_vol = 0.5 * leg_x * leg_y * extrude_h
        assert abs(vol - expected_vol) < 0.1, f"Volume: expected {expected_vol}, got {vol}"
    
        # Face count: 5 (2 triangular + 3 rectangular)
        assert result.faces().size() == 5, f"Face count: expected 5, got {result.faces().size()}"
    
        # All faces are planar (triangular prism has no curved faces)
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
    
        # Edge count: 9 (3 bottom + 3 top + 3 vertical)
        assert result.edges().size() == 9, f"Edge count: expected 9, got {result.edges().size()}"
    
        # Vertex count: 6
        assert result.vertices().size() == 6, f"Vertex count: expected 6, got {result.vertices().size()}"
    
        # Bottom face at z=0
        bottom_z = result.faces("<Z").val().Center().z
        assert abs(bottom_z) < TOL, f"Bottom face Z center: expected 0.0, got {bottom_z}"
    
        # Top face at z=extrude_h
        top_z = result.faces(">Z").val().Center().z
        assert abs(top_z - extrude_h) < TOL, f"Top face Z center: expected {extrude_h}, got {top_z}"
    
        # Right angle at origin: check bounding box starts at (0,0,0)
        assert abs(bb.xmin) < TOL, f"BBox xmin: expected 0.0, got {bb.xmin}"
        assert abs(bb.ymin) < TOL, f"BBox ymin: expected 0.0, got {bb.ymin}"
        assert abs(bb.zmin) < TOL, f"BBox zmin: expected 0.0, got {bb.zmin}"
    
        # No cylindrical faces (pure prism)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00675092/gpt_generated.stl')
