import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 0.61135   # meters (used as working units)
        width  = 0.36026   # meters
        height = 0.33843   # meters
    
        # --- Step 1: Create rectangular prism centered at origin ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"[Step 1 - Box] BoundingBox:")
        print(f"  xlen={bb.xlen:.6f} (expected {length:.6f}) {'PASS' if abs(bb.xlen - length) < 1e-5 else 'MISMATCH'}")
        print(f"  ylen={bb.ylen:.6f} (expected {width:.6f})  {'PASS' if abs(bb.ylen - width) < 1e-5 else 'MISMATCH'}")
        print(f"  zlen={bb.zlen:.6f} (expected {height:.6f}) {'PASS' if abs(bb.zlen - height) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Box] Volume: {vol:.8f} (expected {expected_vol:.8f}) {'PASS' if abs(vol - expected_vol) / expected_vol < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Box] Faces: {face_count} (expected 6 for a box) {'PASS' if face_count == 6 else 'MISMATCH'}")
        print(f"[Step 1 - Box] Edges: {edge_count} (expected 12 for a box) {'PASS' if edge_count == 12 else 'MISMATCH'}")
        print(f"[Step 1 - Box] Vertices: {vertex_count} (expected 8 for a box) {'PASS' if vertex_count == 8 else 'MISMATCH'}")
    
        # --- Debug: Centering check ---
        center = result.val().Center()
        print(f"[Step 1 - Box] Center: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})")
        print(f"  Centered at origin: {'PASS' if abs(center.x) < 1e-5 and abs(center.y) < 1e-5 and abs(center.z) < 1e-5 else 'MISMATCH'}")
    
        # --- Debug: BoundingBox min/max symmetry ---
        print(f"[Step 1 - Box] xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f} (symmetric: {'PASS' if abs(bb.xmin + bb.xmax) < 1e-5 else 'MISMATCH'})")
        print(f"[Step 1 - Box] ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f} (symmetric: {'PASS' if abs(bb.ymin + bb.ymax) < 1e-5 else 'MISMATCH'})")
        print(f"[Step 1 - Box] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f} (symmetric: {'PASS' if abs(bb.zmin + bb.zmax) < 1e-5 else 'MISMATCH'})")
    
        # --- Final object verification ---
        TOL = 1e-5
        REL_TOL = 1e-4
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width)  < TOL, f"Y width:  expected {width},  got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Centering at origin: bounding box should be symmetric about 0
        assert abs(bb.xmin + bb.xmax) < TOL, f"X not centered: xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < TOL, f"Y not centered: ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmin + bb.zmax) < TOL, f"Z not centered: zmin={bb.zmin}, zmax={bb.zmax}"
    
        # Bounding box min/max values
        assert abs(bb.xmin - (-length / 2)) < TOL, f"xmin: expected {-length/2}, got {bb.xmin}"
        assert abs(bb.xmax - ( length / 2)) < TOL, f"xmax: expected { length/2}, got {bb.xmax}"
        assert abs(bb.ymin - (-width  / 2)) < TOL, f"ymin: expected {-width/2},  got {bb.ymin}"
        assert abs(bb.ymax - ( width  / 2)) < TOL, f"ymax: expected { width/2},  got {bb.ymax}"
        assert abs(bb.zmin - (-height / 2)) < TOL, f"zmin: expected {-height/2}, got {bb.zmin}"
        assert abs(bb.zmax - ( height / 2)) < TOL, f"zmax: expected { height/2}, got {bb.zmax}"
    
        # Volume
        expected_vol = length * width * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < REL_TOL, \
            f"Volume: expected {expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Topology: a box has 6 faces, 12 edges, 8 vertices
        assert result.faces().size()    == 6,  f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size()    == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8,  f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces should be planar
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces (no holes)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Center of mass at origin
        center = result.val().Center()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z}"
    
        # One solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00031181/gpt_generated.stl')
