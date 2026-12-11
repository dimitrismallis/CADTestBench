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
        length = 200.0   # very long (X)
        width  = 60.0    # wide (Y)
        height = 15.0    # short (Z)
    
        # --- Step 1: Create the rectangular prism (box) ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        expected_vol = length * width * height
    
        print(f"[Step 1 - Rectangular Prism] BoundingBox:")
        print(f"  xlen = {bb.xlen:.4f}  (expected {length})")
        print(f"  ylen = {bb.ylen:.4f}  (expected {width})")
        print(f"  zlen = {bb.zlen:.4f}  (expected {height})")
        print(f"[Step 1 - Rectangular Prism] Volume: {vol:.4f}  (expected {expected_vol:.4f})")
        print(f"[Step 1 - Rectangular Prism] Faces:    {face_count}  (expected 6 for a box)")
        print(f"[Step 1 - Rectangular Prism] Edges:    {edge_count}  (expected 12 for a box)")
        print(f"[Step 1 - Rectangular Prism] Vertices: {vertex_count}  (expected 8 for a box)")
    
        dim_ok  = (abs(bb.xlen - length) < 0.01 and
                   abs(bb.ylen - width)  < 0.01 and
                   abs(bb.zlen - height) < 0.01)
        vol_ok  = abs(vol - expected_vol) < 0.01
        topo_ok = (face_count == 6 and edge_count == 12 and vertex_count == 8)
    
        print(f"[Step 1 - Rectangular Prism] Dimensions: {'PASS' if dim_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Volume:     {'PASS' if vol_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Topology:   {'PASS' if topo_ok else 'MISMATCH'}")
    
        # Proportions check: length >> width >> height
        is_very_long = length >= 3 * width
        is_wide      = width  >= 2 * height
        print(f"[Step 1 - Rectangular Prism] Very long (length >= 3×width): {'PASS' if is_very_long else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Wide (width >= 2×height):      {'PASS' if is_wide      else 'MISMATCH'}")
    
        # Center of mass should be at origin (box is centered by default)
        center = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Rectangular Prism] Center of mass: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})  (expected 0, 0, 0)")
        center_ok = (abs(center.x) < 0.01 and abs(center.y) < 0.01 and abs(center.z) < 0.01)
        print(f"[Step 1 - Rectangular Prism] Center:     {'PASS' if center_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width)  < TOL, f"Y width:  expected {width},  got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen:.4f}"
    
        # Volume
        expected_vol = length * width * height
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Topology: a simple box has 6 faces, 12 edges, 8 vertices
        assert result.faces().size()    == 6,  f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges().size()    == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8,  f"Vertices: expected 8, got {result.vertices().size()}"
    
        # All faces are planar
        assert result.faces("%Plane").size() == 6, \
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces (it's a plain box)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Proportions: very long, wide, short
        assert length >= 3 * width, \
            f"Proportion check: length ({length}) should be >= 3 × width ({width})"
        assert width >= 2 * height, \
            f"Proportion check: width ({width}) should be >= 2 × height ({height})"
    
        # Center of mass at origin
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z:.4f}"
    
        # Bounding box min/max symmetry (centered box)
        assert abs(bb.xmin + bb.xmax) < TOL, f"X not centered: xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymin + bb.ymax) < TOL, f"Y not centered: ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmin + bb.zmax) < TOL, f"Z not centered: zmin={bb.zmin}, zmax={bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00007362/gpt_generated.stl')
