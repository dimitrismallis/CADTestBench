import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        rect_x = 40.0   # rectangle width along X
        rect_y = 25.0   # rectangle depth along Y
        height = 10.0   # extrusion height along +Z
        TOL = 1e-3
    
        # --- Step 1: Create 2D rectangular sketch (pending wire on XY) ---
        wp = cq.Workplane("XY").rect(rect_x, rect_y)
    
        # --- Debug: Step 1 ---
        step1_shape = wp.val()
        bb1 = step1_shape.BoundingBox()
        print(f"[Step 1 - 2D rectangle] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - 2D rectangle] Expected ~x={rect_x:.3f}, y={rect_y:.3f}, z~0")
        print(f"[Step 1 - 2D rectangle] Stack size: {wp.size()} (expected: 1 pending wire)")
        print(f"[Step 1 - 2D rectangle] Edges: {wp.edges().size()} (expected: 4)")
        print(
            "[Step 1 - 2D rectangle] "
            + ("PASS" if abs(bb1.xlen - rect_x) < TOL and abs(bb1.ylen - rect_y) < TOL else "MISMATCH: rectangle size wrong")
        )
    
        # --- Step 2: Extrude the rectangle to create a 3D solid ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_vol2 = rect_x * rect_y * height
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected: x={rect_x:.3f}, y={rect_y:.3f}, z={height:.3f}")
        print(f"[Step 2 - Extrude] Z range: zmin={bb2.zmin:.3f}, zmax={bb2.zmax:.3f} (expected: 0.000 to {height:.3f})")
        print(f"[Step 2 - Extrude] Volume: {vol2:.3f}, expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrude] Edges: {result.edges().size()} (expected: 12)")
        print(
            "[Step 2 - Extrude] "
            + (
                "PASS"
                if abs(bb2.xlen - rect_x) < TOL and abs(bb2.ylen - rect_y) < TOL and abs(bb2.zlen - height) < TOL
                else "MISMATCH: extrude dimensions wrong"
            )
        )
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - rect_x) < TOL, f"X length: expected {rect_x}, got {bb.xlen}"
        assert abs(bb.ylen - rect_y) < TOL, f"Y length: expected {rect_y}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z length: expected {height}, got {bb.zlen}"
    
        # Expected Z placement for a simple extrude from the XY plane (starts at z=0, goes to +height)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Volume
        expected_vol = rect_x * rect_y * height
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # Topology expectations for a rectangular prism
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
        assert final.faces().size() == 6, f"Faces: expected 6, got {final.faces().size()}"
        assert final.edges().size() == 12, f"Edges: expected 12, got {final.edges().size()}"
    
        # Face types
        assert final.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {final.faces('%Plane').size()}"
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Placement sanity: centered in X/Y; center Z should be height/2 for a +Z extrude from z=0
        cx, cy, cz = solid.Center().toTuple()
        assert abs(cx) < TOL and abs(cy) < TOL, f"Center XY: expected (0,0), got {(cx, cy)}"
        assert abs(cz - height / 2.0) < TOL, f"Center Z: expected {height/2.0}, got {cz}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00006863/gpt_generated.stl')
