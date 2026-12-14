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
        # --- Parameters (mm) ---
        head_across_flats = 12.0
        head_thickness = 5.0
    
        shank_diameter = 6.0
        shank_length = 20.0
    
        # Regular hex relations:
        # across_flats = circumdiameter * cos(30°)
        # => circumdiameter = across_flats / cos(30°)
        cos30 = math.cos(math.radians(30.0))
        hex_circum_diameter = head_across_flats / cos30  # across corners (vertex-to-vertex)
    
        # --- Step 1: Hex head ---
        # cq polygon(6, D) is taken here as "across corners" for our environment (per observed bbox behavior).
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_circum_diameter)
            .extrude(head_thickness)
        )
    
        # --- Step 2: Shank ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(shank_diameter / 2.0)
            .extrude(shank_length)
        )
    
        # --- Final object verification ---
        TOL = 0.02
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_zlen = head_thickness + shank_length
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_zlen) < TOL, f"Z max: expected {expected_zlen}, got {bb.zmax}"
    
        # Hex bbox: depending on orientation, bbox spans {D, D*cos30} in X/Y.
        expected_span_big = hex_circum_diameter
        expected_span_small = hex_circum_diameter * cos30  # should equal head_across_flats
    
        spans = sorted([bb.xlen, bb.ylen])
        expected_spans = sorted([expected_span_small, expected_span_big])
        assert abs(spans[0] - expected_spans[0]) < TOL, (
            f"Overall XY smaller span: expected {expected_spans[0]}, got {spans[0]} (xlen={bb.xlen}, ylen={bb.ylen})"
        )
        assert abs(spans[1] - expected_spans[1]) < TOL, (
            f"Overall XY larger span: expected {expected_spans[1]}, got {spans[1]} (xlen={bb.xlen}, ylen={bb.ylen})"
        )
    
        # Confirm that the computed small span matches the requested across-flats
        assert abs(expected_span_small - head_across_flats) < 1e-9, (
            f"Derived across-flats mismatch: expected {head_across_flats}, got {expected_span_small}"
        )
    
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (shank), got {cyl_faces}"
    
        planar_faces = result.faces("%PLANE").size()
        assert planar_faces == 9, f"Planar faces: expected 9, got {planar_faces}"
    
        # Volume check
        hex_area = (math.sqrt(3.0) / 2.0) * (head_across_flats ** 2)
        head_vol = hex_area * head_thickness
        shank_vol = math.pi * (shank_diameter / 2.0) ** 2 * shank_length
        expected_vol = head_vol + shank_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
        assert 0.0 < com.z < expected_zlen, f"Center of mass Z: expected between 0 and {expected_zlen}, got {com.z}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00689964/gpt_generated.stl')
