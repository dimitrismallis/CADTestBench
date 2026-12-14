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
        s = 0.61859          # hex side length
        head_h = 0.214286    # hex head extrusion
        shank_d = 0.321427   # inner circle diameter
        shank_h = 0.75025    # shank extrusion upward from head top
    
        # For a regular hexagon: side length == circumradius R.
        # CadQuery polygon() expects circumdiameter.
        hex_circ_diam = 2.0 * s
    
        # --- Step 1: Hexagonal head ---
        result = cq.Workplane("XY").polygon(6, hex_circ_diam).extrude(head_h)
    
        # --- Step 2: Cylindrical shank extruded from head top ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(shank_d / 2.0)
            .extrude(shank_h)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # For a regular hex with circumradius R=s:
        # across-corners = 2*s, across-flats = sqrt(3)*s.
        # CadQuery's default orientation yields Xlen=across-corners, Ylen=across-flats (as observed).
        expected_x = 2.0 * s
        expected_y = math.sqrt(3.0) * s
        expected_z = head_h + shank_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Centering and Z extents
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
    
        # Single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # One cylindrical side face for the shank
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (shank), got {cyl_faces}"
    
        # Volume check: hex prism + cylinder (no overlap volume besides interface)
        hex_area = (3.0 * math.sqrt(3.0) / 2.0) * (s ** 2)
        head_vol = hex_area * head_h
        cyl_vol = math.pi * (shank_d / 2.0) ** 2 * shank_h
        expected_vol = head_vol + cyl_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Containment: inside shank, outside shank
        mid_z = head_h + 0.5 * shank_h
        assert solid.isInside((0, 0, mid_z), tolerance=1e-6), (
            "Containment: expected point inside shank, but it was outside"
        )
        assert not solid.isInside((shank_d, 0, mid_z), tolerance=1e-6), (
            "Containment: expected point outside shank to be outside, but it was inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00689964/gpt_generated.stl')
