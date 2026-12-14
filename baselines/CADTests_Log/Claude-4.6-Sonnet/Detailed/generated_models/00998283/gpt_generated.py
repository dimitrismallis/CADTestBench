import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base   = 0.3
        top    = 0.225
        height = 0.1875
        length = 0.75   # extrusion length
    
        # Derived half-widths
        half_base = base / 2.0    # 0.15
        half_top  = top  / 2.0    # 0.1125
        half_h    = height / 2.0  # 0.09375
    
        # --- Step 1: Build the isosceles trapezium as a closed wire on XY plane ---
        # Vertices (centered at origin):
        #   BL = (-half_base, -half_h)
        #   BR = ( half_base, -half_h)
        #   TR = ( half_top,   half_h)
        #   TL = (-half_top,   half_h)
        result = (
            cq.Workplane("XY")
            .moveTo(-half_base, -half_h)
            .lineTo( half_base, -half_h)
            .lineTo( half_top,   half_h)
            .lineTo(-half_top,   half_h)
            .close()
            .extrude(length)
        )
    
        # --- Debug: Step 1 - Trapezium sketch + extrude ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.5 * (base + top) * height * length
        face_count = result.faces().size()
        print(f"[Step 1 - Trapezoid Prism] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Trapezoid Prism] Expected BB: x={base:.5f}, y={height:.5f}, z={length:.5f}")
        print(f"[Step 1 - Trapezoid Prism] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Trapezoid Prism] Face count: {face_count} (expected 6 for a prism)")
        print(f"[Step 1 - Trapezoid Prism] BB X: {'PASS' if abs(bb.xlen - base)   < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] BB Y: {'PASS' if abs(bb.ylen - height) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] BB Z: {'PASS' if abs(bb.zlen - length) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] Volume: {'PASS' if abs(vol - expected_vol) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Trapezoid Prism] Faces: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Center of mass check ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Center of Mass] CoM: ({com.x:.5f}, {com.y:.5f}, {com.z:.5f})")
        print(f"[Step 2 - Center of Mass] Expected CoM near (0, 0, {length/2:.5f})")
        print(f"[Step 2 - Center of Mass] X centered: {'PASS' if abs(com.x) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Center of Mass] Z centered: {'PASS' if abs(com.z - length/2) < 1e-4 else 'MISMATCH'}")
    
        # --- Debug: Step 3 - Face type checks ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 3 - Face Types] Planar faces: {planar_faces} (expected 6 for trapezoidal prism)")
        print(f"[Step 3 - Face Types] {'PASS' if planar_faces == 6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        assert abs(bb.xlen - base)   < TOL, f"BB X: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"BB Y: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - length) < TOL, f"BB Z: expected {length}, got {bb.zlen}"
    
        expected_vol = 0.5 * (base + top) * height * length
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Check the two trapezoidal end faces (perpendicular to Z)
        top_bottom_faces = result.faces("|Z").size()
        assert top_bottom_faces == 2, \
            f"Top/bottom trapezoidal faces: expected 2, got {top_bottom_faces}"
    
        # Check the four side faces (parallel to Z)
        side_faces = result.faces("#Z").size()
        assert side_faces == 4, \
            f"Side faces: expected 4, got {side_faces}"
    
        # Check symmetry: CoM should be at x=0, y≈0 (centroid of isosceles trapezoid), z=length/2
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X not centered: got {com.x}"
        assert abs(com.z - length / 2.0) < TOL, f"CoM Z: expected {length/2.0}, got {com.z}"
    
        # Check bounding box min/max
        assert abs(bb.xmin - (-half_base)) < TOL, f"BB xmin: expected {-half_base}, got {bb.xmin}"
        assert abs(bb.xmax -   half_base)  < TOL, f"BB xmax: expected {half_base}, got {bb.xmax}"
        assert abs(bb.ymin - (-half_h))    < TOL, f"BB ymin: expected {-half_h}, got {bb.ymin}"
        assert abs(bb.ymax -   half_h)     < TOL, f"BB ymax: expected {half_h}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0)          < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - length)       < TOL, f"BB zmax: expected {length}, got {bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998283/gpt_generated.stl')
