import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 1.5
        width  = 0.83721
        height = 0.07849
    
        # --- Step 1: Create rectangular prism centered on XY plane at origin ---
        # centered=(True, True, False) → centered in X and Y, base starts at z=0
        result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
    
        print(f"[Step 1 - Box] BoundingBox:")
        print(f"  xlen={bb.xlen:.5f} (expected {length:.5f})")
        print(f"  ylen={bb.ylen:.5f} (expected {width:.5f})")
        print(f"  zlen={bb.zlen:.5f} (expected {height:.5f})")
        print(f"  xmin={bb.xmin:.5f}, xmax={bb.xmax:.5f}")
        print(f"  ymin={bb.ymin:.5f}, ymax={bb.ymax:.5f}")
        print(f"  zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f}")
        print(f"[Step 1 - Box] Volume: {vol:.6f} (expected {expected_vol:.6f})")
        print(f"[Step 1 - Box] Face count: {face_count} (expected 6 for a box)")
    
        x_ok   = abs(bb.xlen - length) < 0.001
        y_ok   = abs(bb.ylen - width)  < 0.001
        z_ok   = abs(bb.zlen - height) < 0.001
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.01
        base_z_ok = abs(bb.zmin - 0.0) < 0.001
        face_ok   = face_count == 6
    
        print(f"[Step 1 - Box] X dim:    {'PASS' if x_ok   else 'MISMATCH'}")
        print(f"[Step 1 - Box] Y dim:    {'PASS' if y_ok   else 'MISMATCH'}")
        print(f"[Step 1 - Box] Z dim:    {'PASS' if z_ok   else 'MISMATCH'}")
        print(f"[Step 1 - Box] Volume:   {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Box] Base@z=0: {'PASS' if base_z_ok else 'MISMATCH'}")
        print(f"[Step 1 - Box] Faces:    {'PASS' if face_ok   else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen}"
    
        # Base centered on origin in XY: xmin=-length/2, xmax=+length/2
        assert abs(bb.xmin - (-length / 2)) < TOL, \
            f"xmin: expected {-length/2}, got {bb.xmin}"
        assert abs(bb.xmax - ( length / 2)) < TOL, \
            f"xmax: expected {length/2}, got {bb.xmax}"
        assert abs(bb.ymin - (-width / 2)) < TOL, \
            f"ymin: expected {-width/2}, got {bb.ymin}"
        assert abs(bb.ymax - ( width / 2)) < TOL, \
            f"ymax: expected {width/2}, got {bb.ymax}"
    
        # Base at z=0, top at z=height
        assert abs(bb.zmin - 0.0) < TOL, \
            f"zmin (base): expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, \
            f"zmax (top): expected {height}, got {bb.zmax}"
    
        # Volume
        expected_vol = length * width * height
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count (a box has exactly 6 faces)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Edge count (a box has exactly 12 edges)
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count (a box has exactly 8 vertices)
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Center of mass should be at (0, 0, height/2)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x - 0.0)          < TOL, f"CoM x: expected 0.0, got {com.x}"
        assert abs(com.y - 0.0)          < TOL, f"CoM y: expected 0.0, got {com.y}"
        assert abs(com.z - height / 2.0) < TOL, f"CoM z: expected {height/2.0}, got {com.z}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00009863/gpt_generated.stl')
