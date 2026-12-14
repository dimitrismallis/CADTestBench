import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Tolerances
        DIM_TOL = 1e-5
        VOL_TOL = 1e-8
    
        # Parameters (units as provided)
        length = 0.42
        width = 0.75
        height = 0.015
    
        # --- Step 1: Create 2D rectangle profile on XY (pending wire) ---
        wp = cq.Workplane("XY").rect(length, width)
    
        # --- Debug: Step 1 ---
        wire = wp.val()  # this is a Wire, not a Face
        bb1 = wire.BoundingBox()
        # Wire.Area() is 0 for open area measures; validate via bounding box + edge count instead
        edge_count = wp.edges().size()
        print(f"[Step 1 - 2D rectangle wire] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} (expected z~0)")
        print(f"[Step 1 - 2D rectangle wire] Edges: {edge_count} (expected 4)")
        print(f"[Step 1 - 2D rectangle wire] Expected rectangle area (parametric): {length*width:.9f}")
        print(
            f"[Step 1 - 2D rectangle wire] "
            f"{'PASS' if abs(bb1.xlen - length) < DIM_TOL and abs(bb1.ylen - width) < DIM_TOL and edge_count == 4 else 'MISMATCH: profile dimensions/edge count'}"
        )
    
        # --- Step 2: Extrude by height to create 3D solid ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        actual_vol = solid.Volume()
        expected_vol = length * width * height
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected {length} x {width} x {height})")
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.12f} (expected {expected_vol:.12f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected 6)")
        print(
            f"[Step 2 - Extrude] "
            f"{'PASS' if abs(bb2.xlen - length) < DIM_TOL and abs(bb2.ylen - width) < DIM_TOL and abs(bb2.zlen - height) < DIM_TOL else 'MISMATCH: solid dimensions'}"
        )
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < DIM_TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < DIM_TOL, f"Overall Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < DIM_TOL, f"Overall Z extrude: expected {height}, got {bb.zlen}"
    
        vol = result.val().Volume()
        expected_vol = length * width * height
        assert abs(vol - expected_vol) < VOL_TOL, f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00006013/gpt_generated.stl')
