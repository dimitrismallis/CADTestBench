import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-6
    
        # --- Step 1: Create 2D square profile 1.5 x 1.5 on XY plane ---
        side_x = 1.5
        side_y = 1.5
        profile = cq.Workplane("XY").rect(side_x, side_y)
    
        # --- Debug: Step 1 ---
        # Note: At this stage we have a pending wire; faces() likely empty until extrusion.
        wire_count = profile.wires().size()
        edge_count = profile.edges().size()
        face_count = profile.faces().size()
        print(f"[Step 1 - 2D profile] Wires on stack: {wire_count} (expected: >= 1)")
        print(f"[Step 1 - 2D profile] Edges selectable: {edge_count} (expected: 4 for a rectangle wire)")
        print(f"[Step 1 - 2D profile] Faces selectable: {face_count} (expected: 0 before extrusion)")
        # A soft PASS check (edge_count can vary if multiple wires are present, but should be 4 here)
        print(f"[Step 1 - 2D profile] {'PASS' if wire_count >= 1 and edge_count == 4 else 'MISMATCH: unexpected wire/edge count'}")
    
        # --- Step 2: Extrude to height 0.75 in +Z ---
        height = 0.75
        result = profile.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = side_x * side_y * height
        faces_total = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} (expected: {side_x} x {side_y} x {height})")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 2 - Extrude] Faces total: {faces_total} (expected: 6 for a rectangular prism)")
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 6)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {cyl_faces} (expected: 0)")
        ok_dims = (abs(bb.xlen - side_x) < 1e-5 and abs(bb.ylen - side_y) < 1e-5 and abs(bb.zlen - height) < 1e-5)
        ok_vol = abs(vol - expected_vol) < 1e-5
        ok_faces = (faces_total == 6 and planar_faces == 6 and cyl_faces == 0)
        print(f"[Step 2 - Extrude] {'PASS' if (ok_dims and ok_vol and ok_faces) else 'MISMATCH: dimensions/volume/faces incorrect'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert abs(bb.xlen - side_x) < 1e-6, f"X size: expected {side_x}, got {bb.xlen}"
        assert abs(bb.ylen - side_y) < 1e-6, f"Y size: expected {side_y}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-6, f"Z size: expected {height}, got {bb.zlen}"
    
        expected_vol = side_x * side_y * height
        assert abs(vol - expected_vol) < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Center should be at origin in X/Y, and at height/2 in Z (because extrude goes +Z from XY plane)
        c = result.val().Center()
        assert abs(c.x - 0.0) < 1e-6 and abs(c.y - 0.0) < 1e-6, f"Center XY: expected (0,0), got ({c.x},{c.y})"
        assert abs(c.z - (height / 2.0)) < 1e-6, f"Center Z: expected {height/2.0}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00008597/gpt_generated.stl')
