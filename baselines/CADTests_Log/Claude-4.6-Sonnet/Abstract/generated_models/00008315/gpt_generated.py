import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 200.0   # very long (X direction)
        width  = 10.0    # very narrow (Y direction)
        height = 80.0    # tall (Z direction)
    
        # --- Step 1: Create the rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
    
        print(f"[Step 1 - Rectangular Prism] BoundingBox:")
        print(f"  xlen = {bb.xlen:.4f}  (expected {length})")
        print(f"  ylen = {bb.ylen:.4f}  (expected {width})")
        print(f"  zlen = {bb.zlen:.4f}  (expected {height})")
        print(f"[Step 1 - Rectangular Prism] Volume: {vol:.4f}  (expected {expected_vol:.4f})")
        print(f"[Step 1 - Rectangular Prism] Face count: {face_count}  (expected 6 for a box)")
    
        x_ok  = abs(bb.xlen - length) < 0.01
        y_ok  = abs(bb.ylen - width)  < 0.01
        z_ok  = abs(bb.zlen - height) < 0.01
        v_ok  = abs(vol - expected_vol) < 0.01
        f_ok  = face_count == 6
    
        print(f"[Step 1 - Rectangular Prism] xlen check: {'PASS' if x_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] ylen check: {'PASS' if y_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] zlen check: {'PASS' if z_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Volume check: {'PASS' if v_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Face count check: {'PASS' if f_ok else 'MISMATCH'}")
    
        # --- Step 2: Verify proportions (very long >> tall >> very narrow) ---
        long_vs_narrow = bb.xlen / bb.ylen   # should be >> 1
        tall_vs_narrow = bb.zlen / bb.ylen   # should be > 1
        long_vs_tall   = bb.xlen / bb.zlen   # should be > 1
    
        print(f"\n[Step 2 - Proportions]")
        print(f"  length / width  = {long_vs_narrow:.2f}  (expected >> 1, 'very long' vs 'very narrow')")
        print(f"  height / width  = {tall_vs_narrow:.2f}  (expected > 1, 'tall' vs 'very narrow')")
        print(f"  length / height = {long_vs_tall:.2f}  (expected > 1, 'very long' vs 'tall')")
        print(f"[Step 2 - Proportions] very long vs narrow: {'PASS' if long_vs_narrow >= 10 else 'MISMATCH'}")
        print(f"[Step 2 - Proportions] tall vs narrow:      {'PASS' if tall_vs_narrow >= 4  else 'MISMATCH'}")
        print(f"[Step 2 - Proportions] very long vs tall:   {'PASS' if long_vs_tall   >= 2  else 'MISMATCH'}")
    
        # --- Step 3: Verify centering at origin ---
        center = result.val().Center()
        print(f"\n[Step 3 - Centering]")
        print(f"  Center: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})  (expected ~0, 0, 0)")
        centered_ok = abs(center.x) < 0.01 and abs(center.y) < 0.01 and abs(center.z) < 0.01
        print(f"[Step 3 - Centering] {'PASS' if centered_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen:.4f}"
    
        # Volume
        expected_vol = length * width * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count (a rectangular prism has exactly 6 faces)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Edge count (a rectangular prism has exactly 12 edges)
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count (a rectangular prism has exactly 8 vertices)
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Proportions: very long >> tall >> very narrow
        assert bb.xlen / bb.ylen >= 10, \
            f"Proportion 'very long vs very narrow': expected ratio >= 10, got {bb.xlen/bb.ylen:.2f}"
        assert bb.zlen / bb.ylen >= 4, \
            f"Proportion 'tall vs very narrow': expected ratio >= 4, got {bb.zlen/bb.ylen:.2f}"
        assert bb.xlen / bb.zlen >= 2, \
            f"Proportion 'very long vs tall': expected ratio >= 2, got {bb.xlen/bb.zlen:.2f}"
    
        # Centering at origin
        center = result.val().Center()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z:.4f}"
    
        # Bounding box min/max symmetry (centered box)
        assert abs(bb.xmin + bb.xmax) < TOL, \
            f"X symmetry: xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}"
        assert abs(bb.ymin + bb.ymax) < TOL, \
            f"Y symmetry: ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}"
        assert abs(bb.zmin + bb.zmax) < TOL, \
            f"Z symmetry: zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00008315/gpt_generated.stl')
