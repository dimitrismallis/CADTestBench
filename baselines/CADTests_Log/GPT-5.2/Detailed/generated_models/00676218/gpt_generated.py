import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        base_side = 1.5
        h = 0.023438
        margin = 0.05625
        top_side = base_side - 2 * margin
    
        # --- Step 1: Base square extruded to height h ---
        result = cq.Workplane("XY").rect(base_side, base_side).extrude(h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = base_side * base_side * h
        print(f"[Step 1 - Base] BoundingBox (x,y,z)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"expected=({base_side:.6f}, {base_side:.6f}, {h:.6f})")
        print(f"[Step 1 - Base] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f} expected=(0.000000, {h:.6f})")
        print(f"[Step 1 - Base] Volume={vol1:.9f} expected={expected_vol1:.9f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} (expected 6 for a rectangular prism)")
        print(f"[Step 1 - Base] Planar faces={result.faces('%Plane').size()} (expected 6)")
        ok1 = (
            abs(bb1.xlen - base_side) < 1e-6 and
            abs(bb1.ylen - base_side) < 1e-6 and
            abs(bb1.zlen - h) < 1e-6 and
            abs(vol1 - expected_vol1) / expected_vol1 < 1e-6 and
            result.faces().size() == 6
        )
        print(f"[Step 1 - Base] {'PASS' if ok1 else 'MISMATCH: base dimensions/volume/faces off'}")
    
        # --- Step 2: Smaller centered square on top, extruded upward by h ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").rect(top_side, top_side).extrude(h)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2 = expected_vol1 + (top_side * top_side * h)
        expected_planar_faces = 11  # includes the horizontal "terrace" face at z=h around the upper square
        expected_vertical_faces = 8  # 4 outer + 4 inner step walls
        print(f"[Step 2 - Top step] top_side={top_side:.6f} (base_side - 2*margin)")
        print(f"[Step 2 - Top step] BoundingBox (x,y,z)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"expected=({base_side:.6f}, {base_side:.6f}, {(2*h):.6f})")
        print(f"[Step 2 - Top step] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} expected=(0.000000, {(2*h):.6f})")
        print(f"[Step 2 - Top step] Volume={vol2:.9f} expected={expected_vol2:.9f}")
        print(f"[Step 2 - Top step] Solids={result.solids().size()} (expected 1)")
        print(f"[Step 2 - Top step] Faces={result.faces().size()} (informational; can vary with modeling kernel)")
        print(f"[Step 2 - Top step] Planar faces={result.faces('%Plane').size()} (expected {expected_planar_faces})")
        print(f"[Step 2 - Top step] Vertical faces (#Z) count={result.faces('#Z').size()} (expected {expected_vertical_faces})")
        ok2 = (
            abs(bb2.xlen - base_side) < 1e-6 and
            abs(bb2.ylen - base_side) < 1e-6 and
            abs(bb2.zlen - (2*h)) < 1e-6 and
            abs(vol2 - expected_vol2) / expected_vol2 < 1e-6 and
            result.solids().size() == 1 and
            result.faces("%Plane").size() == expected_planar_faces and
            result.faces("#Z").size() == expected_vertical_faces
        )
        print(f"[Step 2 - Top step] {'PASS' if ok2 else 'MISMATCH: final dims/volume/face counts off'}")
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - base_side) < TOL, f"X size: expected {base_side}, got {bb.xlen}"
        assert abs(bb.ylen - base_side) < TOL, f"Y size: expected {base_side}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (2 * h)) < TOL, f"Z max: expected {2*h}, got {bb.zmax}"
        assert abs(bb.zlen - (2 * h)) < TOL, f"Z height: expected {2*h}, got {bb.zlen}"
    
        # Volume check (two stacked prisms, no overlap except shared interface)
        expected_total_vol = (base_side * base_side * h) + (top_side * top_side * h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 1e-6, (
            f"Volume: expected {expected_total_vol}, got {actual_vol}"
        )
    
        # Topological checks (step geometry)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == expected_planar_faces, (
            f"Planar faces: expected {expected_planar_faces}, got {result.faces('%Plane').size()}"
        )
        assert result.faces("#Z").size() == expected_vertical_faces, (
            f"Vertical faces (#Z): expected {expected_vertical_faces}, got {result.faces('#Z').size()}"
        )
        assert result.faces(">Z").size() == 1, f"Top face count (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Centering/symmetry: should be centered around origin in X and Y
        c = solid.CenterOfBoundBox()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"XY centering: expected (0,0), got ({c.x},{c.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00676218/gpt_generated.stl')
