import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-6
    
        side = 0.02812
        height = 0.75
    
        # --- Step 1: Create 2D square on XY plane ---
        # Use rect() to create a closed wire, then make it a face via .extrude later.
        wp = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        pending = wp.size()
        faces_ct = wp.faces().size()
        edges_ct = wp.edges().size()
        verts_ct = wp.vertices().size()
        print(f"[Step 1 - 2D square] Stack size (pending geometry): {pending} (expected >= 1)")
        print(f"[Step 1 - 2D square] Faces count: {faces_ct} (expected: 0 before extrusion)")
        print(f"[Step 1 - 2D square] Edges count: {edges_ct} (expected: 4)")
        print(f"[Step 1 - 2D square] Vertices count: {verts_ct} (expected: 4)")
        print(f"[Step 1 - 2D square] {'PASS' if edges_ct == 4 and verts_ct == 4 else 'MISMATCH: expected 4 edges and 4 vertices'}")
    
        # --- Step 2: Extrude square by 0.75 in +Z ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = side * side * height
        print(f"[Step 2 - Extrusion] BoundingBox: x={bb.xlen:.8f}, y={bb.ylen:.8f}, z={bb.zlen:.8f} (expected: {side} x {side} x {height})")
        print(f"[Step 2 - Extrusion] Volume: {vol:.12f} (expected: {expected_vol:.12f})")
        print(f"[Step 2 - Extrusion] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrusion] Edges: {result.edges().size()} (expected: 12)")
        dims_ok = (abs(bb.xlen - side) < 1e-7 and abs(bb.ylen - side) < 1e-7 and abs(bb.zlen - height) < 1e-7)
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-6
        topo_ok = (result.faces().size() == 6 and result.edges().size() == 12)
        print(f"[Step 2 - Extrusion] {'PASS' if (dims_ok and vol_ok and topo_ok) else 'MISMATCH: dims/volume/topology not as expected'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert abs(bb.xlen - side) < 1e-7, f"Overall X size: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < 1e-7, f"Overall Y size: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-7, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        expected_vol = side * side * height
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # A rectangular prism should have 6 planar faces and 12 linear edges
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces().size() == 6, f"Total face count: expected 6, got {result.faces().size()}"
        assert result.edges("%Line").size() == 12, f"Linear edge count: expected 12, got {result.edges('%Line').size()}"
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00008835/gpt_generated.stl')
