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
        # --- Parameters (units as given) ---
        h = 0.75
        od = 0.07812
        id_ = 0.046741
        ro = od / 2.0
        ri = id_ / 2.0
    
        # --- Step 1: Create solid outer cylinder ---
        result = cq.Workplane("XY").cylinder(h, ro, centered=(True, True, False))
    
        # --- Step 2: Cut inner cylinder through entire height to make it hollow ---
        # Use a through cut with a profile on the top face.
        result = result.faces(">Z").workplane().circle(ri).cutThruAll()
    
        # --- Step 3: Translate along Z by half height so it is centered vertically (z: 0..h) ---
        result = result.translate((0, 0, h / 2.0))
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - od) < TOL, f"X length: expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"Y length: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Z length: expected {h}, got {bb.zlen}"
    
        # Positioning: translated by +h/2, and built from z=0..h originally => final z from h/2..3h/2
        assert abs(bb.zmin - (h / 2.0)) < TOL, f"Z min: expected {h/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (1.5 * h)) < TOL, f"Z max: expected {1.5*h}, got {bb.zmax}"
        center = solid.Center()
        assert abs(center.x) < TOL and abs(center.y) < TOL, f"Center XY: expected (0,0), got ({center.x},{center.y})"
        assert abs(center.z - h) < TOL, f"Center Z: expected {h}, got {center.z}"
    
        # Topology: should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer curved face + inner curved face => 2 cylinders
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        # Planar faces: top annulus + bottom annulus => 2 planar faces
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top+bottom annuli), got {plane_faces}"
    
        # Volume check (analytic): pi*(ro^2 - ri^2)*h
        expected_vol = math.pi * (ro**2 - ri**2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00008138/gpt_generated.stl')
