import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-6
    
        side = 0.25
        height = 0.5
    
        # --- Step 1: Create 2D square profile (pending wire) on XY ---
        wp = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        print("[Step 1 - 2D square profile] Stack size:", wp.size(), "(expected: >=1 pending wire)")
        # Pending wires are not solids; face/volume queries are not meaningful yet.
        # But we can still report selections and that there are no solids so far.
        print("[Step 1 - 2D square profile] Solids:", wp.solids().size(), "(expected: 0)")
        print("[Step 1 - 2D square profile] Faces:", wp.faces().size(), "(expected: 0)")
        print("[Step 1 - 2D square profile] PASS" if wp.solids().size() == 0 else "[Step 1 - 2D square profile] MISMATCH: unexpected solids exist")
    
        # --- Step 2: Extrude to height 0.5 along +Z ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_vol = side * side * height
        print(f"[Step 2 - Extrude] BoundingBox (xlen,ylen,zlen)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) "
              f"(expected: {side:.6f}, {side:.6f}, {height:.6f})")
        print(f"[Step 2 - Extrude] Volume={solid.Volume():.9f} (expected: {expected_vol:.9f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6 for a rectangular prism)")
        ok_dims = (abs(bb.xlen - side) < 1e-6 and abs(bb.ylen - side) < 1e-6 and abs(bb.zlen - height) < 1e-6)
        ok_vol = abs(solid.Volume() - expected_vol) < 1e-8
        ok_faces = (result.faces().size() == 6)
        print("[Step 2 - Extrude] PASS" if (ok_dims and ok_vol and ok_faces) else "[Step 2 - Extrude] MISMATCH: dims/vol/faces differ")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert abs(bb.xlen - side) < 1e-6, f"X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < 1e-6, f"Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-6, f"Z length: expected {height}, got {bb.zlen}"
    
        expected_vol = side * side * height
        assert abs(solid.Volume() - expected_vol) < 1e-8, f"Volume: expected {expected_vol}, got {solid.Volume()}"
    
        # For an axis-aligned rectangular prism: 6 planar faces, 12 straight edges, 8 vertices.
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.edges("%Line").size() == 12, f"Linear edges: expected 12, got {result.edges('%Line').size()}"
        assert result.vertices().size() == 8, f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Center should be at origin in X/Y (rect is centered), and at z=height/2 after extrude
        c = solid.Center()
        assert abs(c.x) < 1e-7 and abs(c.y) < 1e-7, f"Center XY: expected (0,0), got ({c.x},{c.y})"
        assert abs(c.z - height/2) < 1e-7, f"Center Z: expected {height/2}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520974/gpt_generated.stl')
