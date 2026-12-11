import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        base_d = 1.5
        base_h = 0.114796
    
        top_d = 1.17857
        top_h = 0.306123
    
        base_r = base_d / 2.0
        top_r = top_d / 2.0
    
        # --- Step 1: Base cylinder (extruded circle) ---
        base = cq.Workplane("XY").circle(base_r).extrude(base_h)
    
        # --- Step 2: Top cylinder (extruded circle) ---
        top = cq.Workplane("XY").circle(top_r).extrude(top_h)
    
        # --- Step 3: Position top cylinder on base and union ---
        result = base.union(top.translate((0, 0, base_h)))
    
        # --- Final object verification ---
        TOL = 1e-3  # small units; keep tolerance tight but practical
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = base_d
        expected_y = base_d
        expected_z = base_h + top_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"BoundingBox X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"BoundingBox Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"BoundingBox Z length: expected {expected_z}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"BoundingBox zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"BoundingBox zmax: expected {expected_z}, got {bb.zmax}"
    
        # Volume check (two stacked cylinders, no overlap volume except a shared interface area of zero thickness)
        expected_vol = math.pi * (base_r ** 2) * base_h + math.pi * (top_r ** 2) * top_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology sanity: should be one solid after union
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer wall of base + outer wall of top = 2
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two outer walls), got {cyl_faces}"
    
        # Planar faces: bottom of base, top of top, and the annular 'shoulder' at the step = 3
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 3, f"Planar faces: expected 3 (bottom, top, shoulder), got {plane_faces}"
    
        # Symmetry: center of mass should lie on the Z axis (x=y=0), and z should be between 0 and total height
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert -TOL <= com.z <= expected_z + TOL, f"Center of mass Z: expected within [0,{expected_z}], got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00004935/gpt_generated.stl')
