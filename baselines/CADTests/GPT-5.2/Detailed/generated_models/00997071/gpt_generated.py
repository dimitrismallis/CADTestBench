import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        main_len = 0.636792
        main_wid = 0.56638
    
        tab_len = 0.636792 + 0.113207 * 2.0
        tab_wid = 0.141509
    
        height = 0.099057
        hole_d = 0.318396
        hole_r = hole_d / 2.0
    
        # --- Step 1: Build 2D profile (main rectangle + two symmetric tabs) ---
        tab_offset_y = (main_wid / 2.0) + (tab_wid / 2.0)
    
        profile = (
            cq.Workplane("XY")
            .rect(main_len, main_wid)
            .center(0, +tab_offset_y).rect(tab_len, tab_wid)
            .center(0, -2.0 * tab_offset_y).rect(tab_len, tab_wid)
            .center(0, +tab_offset_y)  # back to origin
            .combine()  # crucial: boolean-union the overlapping wires into a single face
        )
    
        # --- Step 2: Extrude profile to height ---
        base_solid = profile.extrude(height)
    
        # --- Step 3: Cut central through-hole ---
        result = base_solid.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = tab_len
        expected_y = main_wid + 2.0 * tab_wid
        expected_z = height
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"Centering X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Centering Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Planar faces: top+bottom (2) + outer vertical planar faces (12) = 14
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 14, f"Planar face count: expected 14, got {planar_faces}"
    
        # Cylindrical faces: the through-hole produces exactly 1 cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical face count: expected 1 (through-hole), got {cyl_faces}"
    
        # Hole rims: circular edge on top and bottom faces
        top_circles = result.faces(">Z").edges("%Circle").size()
        bot_circles = result.faces("<Z").edges("%Circle").size()
        assert top_circles == 1, f"Top face circular edges: expected 1 (hole rim), got {top_circles}"
        assert bot_circles == 1, f"Bottom face circular edges: expected 1 (hole rim), got {bot_circles}"
    
        # Through-hole void at center
        assert solid.isInside((0, 0, height / 2.0), tolerance=1e-6) is False, (
            "Center point containment: expected center to be in the hole (not inside solid), "
            f"but isInside returned True"
        )
    
        # Volume check: compare against base solid volume - analytical hole cylinder
        base_vol = base_solid.val().Volume()
        hole_vol = math.pi * (hole_r ** 2) * height
        expected_vol = base_vol - hole_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.002, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Symmetry / COM near center in X/Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
        assert 0.0 < com.z < height, f"Center of mass Z: expected between 0 and {height}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997071/gpt_generated.stl')
