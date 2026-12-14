import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Parameters (treat given "units" as CadQuery length units) ---
        length = 0.75
        main_width = 0.015
        height = 0.3
        top_ext_width = 0.15
        top_ext_height = main_width
    
        # Sketch in XZ, extrude along Y
        x_shift = -top_ext_width / 2.0
    
        # --- Step 2: Sketch an L shape on XZ plane ---
        profile = (
            cq.Workplane("XZ")
            .moveTo(0 + x_shift, 0)
            .lineTo(main_width + x_shift, 0)
            .lineTo(main_width + x_shift, height - top_ext_height)
            .lineTo(top_ext_width + x_shift, height - top_ext_height)
            .lineTo(top_ext_width + x_shift, height)
            .lineTo(0 + x_shift, height)
            .close()
        )
    
        # --- Step 3: Extrude to 3D ---
        result = profile.extrude(length)
    
        # Center the result in Y robustly (based on bounding box after extrusion)
        solid0 = result.val()
        bb0 = solid0.BoundingBox()
        y_center = (bb0.ymin + bb0.ymax) / 2.0
        result = result.translate((0, -y_center, 0))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - top_ext_width) < TOL, f"Overall X: expected {top_ext_width}, got {bb.xlen}"
        assert abs(bb.ylen - length) < TOL, f"Overall Y: expected {length}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Bounding-box center checks
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBoundBox Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - height / 2.0) < TOL, f"CenterOfBoundBox Z: expected {height/2.0}, got {cbb.z}"
    
        # Volume check: volume = (area of L profile) * length
        area_L = (main_width * height) + (top_ext_width * top_ext_height) - (main_width * top_ext_height)
        expected_vol = area_L * length
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("|Y").size() == 2, f"Extrusion cap faces (|Y): expected 2, got {result.faces('|Y').size()}"
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all planar, got {result.faces('%Plane').size()} of {result.faces().size()}"
        )
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672291/gpt_generated.stl')
