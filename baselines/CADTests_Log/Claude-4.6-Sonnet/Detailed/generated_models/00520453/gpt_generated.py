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
        base   = 0.95149
        height = 0.15482
        depth  = 0.11183
    
        half_base = base / 2.0
    
        # Vertices of the isosceles triangle (in XY plane):
        #   A = (-half_base, 0)
        #   B = ( half_base, 0)
        #   C = (0,          height)
    
        # --- Step 1: Draw the isosceles triangle profile ---
        result = (
            cq.Workplane("XY")
            .moveTo(-half_base, 0)
            .lineTo( half_base, 0)
            .lineTo(0,          height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wires = result.vals()
        print(f"[Step 1 - Triangle wire] Number of wires on stack: {len(wires)}")
        # Check bounding box of the wire
        wire = result.val()
        bb = wire.BoundingBox()
        print(f"[Step 1 - Triangle wire] BoundingBox: x=[{bb.xmin:.5f}, {bb.xmax:.5f}], y=[{bb.ymin:.5f}, {bb.ymax:.5f}]")
        print(f"[Step 1 - Triangle wire] xlen={bb.xlen:.5f} (expected {base:.5f})")
        print(f"[Step 1 - Triangle wire] ylen={bb.ylen:.5f} (expected {height:.5f})")
        print(f"[Step 1 - Triangle wire] {'PASS' if abs(bb.xlen - base) < 1e-4 and abs(bb.ylen - height) < 1e-4 else 'MISMATCH: wire dimensions wrong'}")
    
        # --- Step 2: Extrude the triangle profile ---
        result = result.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - Extrude] Expected: x={base:.5f}, y={height:.5f}, z={depth:.5f}")
        vol = result.val().Volume()
        expected_vol = 0.5 * base * height * depth
        print(f"[Step 2 - Extrude] Volume: {vol:.8f}")
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.8f}")
        print(f"[Step 2 - Extrude] Volume ratio: {vol/expected_vol:.6f} (should be ~1.0)")
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected 5 for triangular prism)")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - base) < 1e-4 and abs(bb.ylen - height) < 1e-4 and abs(bb.zlen - depth) < 1e-4 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol)/expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Faces {'PASS' if face_count == 5 else 'MISMATCH: expected 5 faces'}")
    
        # --- Debug: Face types ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected 5 — 2 triangles + 3 rectangles)")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - base) < TOL, \
            f"X extent: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, \
            f"Y extent: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, \
            f"Z extent: expected {depth}, got {bb.zlen}"
    
        # X centering: base is centered on X=0
        assert abs(bb.xmin - (-half_base)) < TOL, \
            f"X min: expected {-half_base}, got {bb.xmin}"
        assert abs(bb.xmax - half_base) < TOL, \
            f"X max: expected {half_base}, got {bb.xmax}"
    
        # Y range: from 0 to height
        assert abs(bb.ymin - 0.0) < TOL, \
            f"Y min: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - height) < TOL, \
            f"Y max: expected {height}, got {bb.ymax}"
    
        # Z range: from 0 to depth (extrude goes up)
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - depth) < TOL, \
            f"Z max: expected {depth}, got {bb.zmax}"
    
        # Volume check
        expected_vol = 0.5 * base * height * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Face count: triangular prism has 5 faces
        assert result.faces().size() == 5, \
            f"Face count: expected 5, got {result.faces().size()}"
    
        # All faces should be planar (triangular prism)
        assert result.faces("%Plane").size() == 5, \
            f"Planar face count: expected 5, got {result.faces('%Plane').size()}"
    
        # Edge count: triangular prism has 9 edges
        edge_count = result.edges().size()
        assert edge_count == 9, \
            f"Edge count: expected 9, got {edge_count}"
    
        # Vertex count: triangular prism has 6 vertices
        vertex_count = result.vertices().size()
        assert vertex_count == 6, \
            f"Vertex count: expected 6, got {vertex_count}"
    
        return result
    
    final_result = create_cad()
    print("\nAll assertions passed — triangular prism created successfully.")
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520453/gpt_generated.stl')
