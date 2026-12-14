import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        length = 60.0  # X size
        width  = 40.0  # Y size
        height = 25.0  # Z size
    
        # --- Step 1: Create rectangular prism (box) ---
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
    
        print(f"[Step 1 - Rectangular prism] BoundingBox (xlen, ylen, zlen): "
              f"{bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f} (expected: {length:.3f}, {width:.3f}, {height:.3f})")
        print(f"[Step 1 - Rectangular prism] Volume: {vol:.3f} (expected: {expected_vol:.3f})")
        print(f"[Step 1 - Rectangular prism] Faces: {face_count} (expected: 6)")
        ok_dims = (abs(bb.xlen - length) < 1e-6 and abs(bb.ylen - width) < 1e-6 and abs(bb.zlen - height) < 1e-6)
        ok_vol = abs(vol - expected_vol) / expected_vol < 1e-6
        ok_faces = (face_count == 6)
        print(f"[Step 1 - Rectangular prism] {'PASS' if (ok_dims and ok_vol and ok_faces) else 'MISMATCH: check dimensions/volume/faces'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        expected_vol = length * width * height
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00003558/gpt_generated.stl')
