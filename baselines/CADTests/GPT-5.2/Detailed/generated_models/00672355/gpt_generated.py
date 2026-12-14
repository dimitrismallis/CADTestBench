import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given in prompt) ---
        cyl_d = 0.95
        cyl_r = cyl_d / 2.0
        cyl_h = 0.475
    
        rect_w = 0.76
        rect_l = 0.70
        rect_extrude_h = 0.2375
    
        # --- Step 1: Base cylinder (base on Z=0) ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r, centered=(True, True, False))
    
        # --- Step 2: Rectangular boss on top face, centered ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(rect_w, rect_l)
            .extrude(rect_extrude_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = cyl_d
        expected_y = cyl_d
        expected_z = cyl_h + rect_extrude_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"BB X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"BB Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"BB Z length: expected {expected_z}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"BB Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"BB Z max: expected {expected_z}, got {bb.zmax}"
    
        # Volume check: cylinder + rectangular prism boss
        expected_vol = (math.pi * cyl_r**2 * cyl_h) + (rect_w * rect_l * rect_extrude_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Outer barrel
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Bottom/top by location (robust)
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
    
        # Planar faces should be at least 7 (2 caps + 5 boss exposed faces), allow splitting
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 7, f"Planar faces: expected >= 7, got {plane_faces}"
    
        # COM on axis
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"Center of mass XY: expected near (0,0), got ({com.x}, {com.y})"
        assert (0.0 - TOL) <= com.z <= (expected_z + TOL), f"Center of mass Z: expected within [0,{expected_z}], got {com.z}"
    
        # Containment checks: inside cylinder and inside boss
        assert solid.isInside((0, 0, cyl_h / 2), tolerance=1e-6), \
            "Containment: expected point inside cylinder to be inside solid"
        assert solid.isInside((0, 0, cyl_h + rect_extrude_h / 2), tolerance=1e-6), \
            "Containment: expected point inside boss to be inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672355/gpt_generated.stl')
