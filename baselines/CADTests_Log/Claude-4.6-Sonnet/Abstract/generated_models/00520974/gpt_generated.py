import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side = 10.0
        extrusion_length = 2 * side  # = 20.0
    
        # --- Step 1: Create a square profile on the XY plane ---
        result = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        wire_count = result.size()
        print(f"[Step 1 - Square profile] Stack size (pending wires): {wire_count}")
        print(f"[Step 1 - Square profile] Expected: 1 pending wire on stack")
        print(f"[Step 1 - Square profile] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 wire on stack'}")
    
        # --- Step 2: Extrude the square by twice the side length ---
        result = result.extrude(extrusion_length)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = side * side * extrusion_length  # 10 * 10 * 20 = 2000
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected BBox: x={side:.2f}, y={side:.2f}, z={extrusion_length:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a rectangular prism)")
        bb_pass = (abs(bb.xlen - side) < 0.01 and
                   abs(bb.ylen - side) < 0.01 and
                   abs(bb.zlen - extrusion_length) < 0.01)
        vol_pass = abs(vol - expected_vol) < 0.01
        face_pass = face_count == 6
        print(f"[Step 2 - Extrude] BBox check: {'PASS' if bb_pass else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume check: {'PASS' if vol_pass else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Face count check: {'PASS' if face_pass else 'MISMATCH'}")
    
        # --- Debug: Additional geometry inspection ---
        top_face    = result.faces(">Z")
        bottom_face = result.faces("<Z")
        # |Z  → ParallelDirSelector: face normal parallel to Z → top + bottom (2 faces)
        parallel_z  = result.faces("|Z")
        # #Z  → PerpendicularDirSelector: face normal perpendicular to Z → 4 side faces
        perp_z      = result.faces("#Z")
        print(f"[Step 2 - Extrude] Top faces (>Z):          {top_face.size()}    (expected: 1)")
        print(f"[Step 2 - Extrude] Bottom faces (<Z):        {bottom_face.size()}    (expected: 1)")
        print(f"[Step 2 - Extrude] Faces parallel to Z (|Z): {parallel_z.size()}    (expected: 2 — top & bottom)")
        print(f"[Step 2 - Extrude] Side faces perp to Z (#Z): {perp_z.size()}   (expected: 4)")
        edge_count   = result.edges().size()
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Edge count:   {edge_count}  (expected: 12)")
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count}   (expected: 8)")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - side) < TOL, \
            f"X dimension: expected {side}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - side) < TOL, \
            f"Y dimension: expected {side}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrusion_length) < TOL, \
            f"Z dimension (extrusion): expected {extrusion_length}, got {bb.zlen:.4f}"
    
        # Extrusion is exactly 2x the side length
        assert abs(bb.zlen - 2 * bb.xlen) < TOL, \
            f"Extrusion length should be 2x side: 2*{bb.xlen:.4f}={2*bb.xlen:.4f}, got {bb.zlen:.4f}"
        assert abs(bb.zlen - 2 * bb.ylen) < TOL, \
            f"Extrusion length should be 2x side: 2*{bb.ylen:.4f}={2*bb.ylen:.4f}, got {bb.zlen:.4f}"
    
        # Volume check
        expected_vol = side * side * extrusion_length
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: 6 faces for a rectangular prism
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Edge count: 12 edges for a rectangular prism
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: 8 vertices for a rectangular prism
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Top and bottom faces (normal parallel to Z): 2 faces via |Z selector
        assert result.faces("|Z").size() == 2, \
            f"|Z face count (top+bottom): expected 2, got {result.faces('|Z').size()}"
    
        # Top face at max Z: exactly 1
        assert result.faces(">Z").size() == 1, \
            f"Top face count: expected 1, got {result.faces('>Z').size()}"
    
        # Bottom face at min Z: exactly 1
        assert result.faces("<Z").size() == 1, \
            f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # 4 side faces with normals perpendicular to Z (#Z selector)
        assert result.faces("#Z").size() == 4, \
            f"Side face count (#Z): expected 4, got {result.faces('#Z').size()}"
    
        # No cylindrical faces (pure rectangular prism)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Center of mass should be at (0, 0, extrusion_length/2)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y: expected 0, got {com.y:.4f}"
        assert abs(com.z - extrusion_length / 2) < TOL, \
            f"Center of mass Z: expected {extrusion_length/2}, got {com.z:.4f}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00520974/gpt_generated.stl')
