import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        base_len_x = 80.0
        base_h_z   = 30.0
    
        step_len_x = 40.0
        step_h_z   = 20.0
    
        half_depth_y = 50.0  # extrude both directions
        total_depth_y = 2.0 * half_depth_y
        total_h_z = base_h_z + step_h_z
    
        # --- Step 1: Create 2D side profile (XZ) as two faces, then combine ---
        base_face_wp = (
            cq.Workplane("XZ")
            .rect(base_len_x, base_h_z, centered=True)
            .translate((0, base_h_z / 2.0))  # put bottom at Z=0
        )
    
        step_face_wp = (
            cq.Workplane("XZ")
            .rect(step_len_x, step_h_z, centered=True)
            .translate((0, base_h_z + step_h_z / 2.0))  # sits on top of base
        )
    
        # add() can carry multiple faces on the stack; combine() merges into one face
        profile = base_face_wp.add(step_face_wp).combine()
    
        # --- Step 2: Extrude along Y, symmetric about Y=0 ---
        result = profile.extrude(half_depth_y, both=True)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - base_len_x) < TOL, f"X length: expected {base_len_x}, got {bb.xlen}"
        assert abs(bb.ylen - total_depth_y) < TOL, f"Y length: expected {total_depth_y}, got {bb.ylen}"
        assert abs(bb.zlen - total_h_z) < TOL, f"Z length: expected {total_h_z}, got {bb.zlen}"
    
        # Placement checks: bottom at Z=0, centered in X and Y
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0.0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0.0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Volume check
        expected_vol = total_depth_y * (base_len_x * base_h_z + step_len_x * step_h_z)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face-type checks: all planar
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Front/back faces (normal ±Y)
        assert result.faces("#Y").size() == 2, f"Faces #Y (front/back): expected 2, got {result.faces('#Y').size()}"
    
        # Bottom face
        assert result.faces("-Z").size() == 1, f"Bottom faces -Z: expected 1, got {result.faces('-Z').size()}"
    
        # Top faces: upper top + two exposed base shoulders
        assert result.faces("+Z").size() == 3, f"Top faces +Z: expected 3, got {result.faces('+Z').size()}"
    
        # Symmetry: COM on X=0 and Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM.x: expected 0.0, got {com.x}"
        assert abs(com.y) < TOL, f"COM.y: expected 0.0, got {com.y}"
    
        # Missing corner outside upper step (above base) should be empty
        outside_pt = (base_len_x / 2.0 - 1.0, 0.0, base_h_z + step_h_z / 2.0)
        assert not solid.isInside(outside_pt, tolerance=1e-6), (
            f"Missing-corner point should be outside but is inside: point={outside_pt}"
        )
    
        # Inside upper step should be solid
        inside_pt = (0.0, 0.0, base_h_z + step_h_z / 2.0)
        assert solid.isInside(inside_pt, tolerance=1e-6), (
            f"Upper-step point should be inside but is outside: point={inside_pt}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00671873/gpt_generated.stl')
