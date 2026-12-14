import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        side = 20.0     # mm (square side length)
        height = 10.0   # mm (extrusion height)
        TOL = 1e-2
    
        # --- Step 1: Create a square profile on XY plane ---
        wp = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        # At this stage we typically have a pending wire (no solid volume yet)
        print("[Step 1 - Square profile] Stack size:", wp.size())
        print("[Step 1 - Square profile] Faces count (expected 0 before extrude):", wp.faces().size())
        print("[Step 1 - Square profile] Edges count (expected 4 for square wire):", wp.edges().size())
        print("[Step 1 - Square profile] PASS/MISMATCH:",
              "PASS" if wp.edges().size() == 4 else "MISMATCH: expected 4 edges for square profile")
    
        # --- Step 2: Extrude the square into a solid ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = side * side * height
    
        print(f"[Step 2 - Extrusion] BoundingBox (x,y,z): {bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f} "
              f"(expected: {side:.2f}, {side:.2f}, {height:.2f})")
        print(f"[Step 2 - Extrusion] Z min/max: {bb.zmin:.2f} to {bb.zmax:.2f} (expected: 0.00 to {height:.2f})")
        print(f"[Step 2 - Extrusion] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Extrusion] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 2 - Extrusion] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        print("[Step 2 - Extrusion] PASS/MISMATCH:",
              "PASS" if (abs(bb.xlen - side) < TOL and abs(bb.ylen - side) < TOL and abs(bb.zlen - height) < TOL)
              else "MISMATCH: bounding box dimensions differ from expected")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.xlen - side) < TOL, f"X size: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Y size: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00008597/gpt_generated.stl')
