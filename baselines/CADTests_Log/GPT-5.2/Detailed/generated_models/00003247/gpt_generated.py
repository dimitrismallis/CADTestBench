import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given in prompt)
        length = 0.3  # X
        width = 0.7   # Y
        height = 0.3  # Z
    
        TOL = 1e-6
    
        # --- Step 1: Create rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
    
        print("[Step 1 - Rectangular prism] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"[Step 1 - Rectangular prism] Expected (L, W, H): "
              f"({length:.6f}, {width:.6f}, {height:.6f})")
        print(f"[Step 1 - Rectangular prism] Volume: {vol:.9f}, Expected: {expected_vol:.9f}")
        print(f"[Step 1 - Rectangular prism] Faces: {face_count}, Expected: 6")
        print("[Step 1 - Rectangular prism] " +
              ("PASS" if (abs(bb.xlen - length) < TOL and abs(bb.ylen - width) < TOL and abs(bb.zlen - height) < TOL
                         and abs(vol - expected_vol) < 1e-8 and face_count == 6)
               else "MISMATCH: dimensions/volume/faces differ from expected"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        expected_vol = length * width * height
        assert abs(vol - expected_vol) < 1e-8, f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6 (box), got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00003247/gpt_generated.stl')
