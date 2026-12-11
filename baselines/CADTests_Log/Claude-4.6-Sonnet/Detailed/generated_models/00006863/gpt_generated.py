import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 0.66788
        width  = 0.75
        height = 0.32847
    
        # --- Step 1: Create extruded rectangle (box) centered at origin ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
    
        print(f"[Step 1 - Extruded Rectangle] BoundingBox:")
        print(f"  xlen = {bb.xlen:.6f}  (expected: {length:.6f})  {'PASS' if abs(bb.xlen - length) < 1e-4 else 'MISMATCH'}")
        print(f"  ylen = {bb.ylen:.6f}  (expected: {width:.6f})   {'PASS' if abs(bb.ylen - width) < 1e-4 else 'MISMATCH'}")
        print(f"  zlen = {bb.zlen:.6f}  (expected: {height:.6f})  {'PASS' if abs(bb.zlen - height) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Extruded Rectangle] Volume: {vol:.6f}  (expected: {expected_vol:.6f})  {'PASS' if abs(vol - expected_vol) / expected_vol < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Extruded Rectangle] Face count: {face_count}  (expected: 6)  {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # Check centering: bounding box should be symmetric about origin
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        print(f"[Step 1 - Extruded Rectangle] Center: ({cx:.6f}, {cy:.6f}, {cz:.6f})  (expected: (0, 0, 0))")
        print(f"  Centered X: {'PASS' if abs(cx) < 1e-6 else 'MISMATCH'}")
        print(f"  Centered Y: {'PASS' if abs(cy) < 1e-6 else 'MISMATCH'}")
        print(f"  Centered Z: {'PASS' if abs(cz) < 1e-6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width)  < TOL, f"Y width:  expected {width},  got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Volume check (within 0.1% tolerance)
        assert abs(vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.6f}, got {vol:.6f}"
    
        # Face count: a simple box has exactly 6 faces
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Edge count: a simple box has exactly 12 edges
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: a simple box has exactly 8 vertices
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Centering: bounding box center should be at origin
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        assert abs(cx) < TOL, f"Center X: expected 0, got {cx}"
        assert abs(cy) < TOL, f"Center Y: expected 0, got {cy}"
        assert abs(cz) < TOL, f"Center Z: expected 0, got {cz}"
    
        # Top and bottom faces at correct Z positions
        assert abs(bb.zmax - height / 2.0) < TOL, \
            f"Top face Z: expected {height/2.0:.6f}, got {bb.zmax:.6f}"
        assert abs(bb.zmin + height / 2.0) < TOL, \
            f"Bottom face Z: expected {-height/2.0:.6f}, got {bb.zmin:.6f}"
    
        # All faces are planar (no cylindrical faces)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00006863/gpt_generated.stl')
