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
        # --- Parameters ---
        base = 0.20312
        height = 0.20312
        extrude_h = 0.75
    
        # --- Step 1: Right triangle profile on XY ---
        tri = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Step 2: Extrude to make a prism ---
        prism = tri.extrude(extrude_h)
    
        # --- Step 3: Rotate -90 degrees around Y-axis (global) ---
        result = prism.rotate((0, 0, 0), (0, 1, 0), -90)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # After rotation about Y by -90°:
        # Original extents: X in [0, base], Y in [0, height], Z in [0, extrude_h]
        # Rotation maps x' = -z, z' = x, y' = y
        # So extents become:
        # X' in [-extrude_h, 0] => xlen = extrude_h
        # Y' in [0, height]     => ylen = height
        # Z' in [0, base]       => zlen = base
        assert abs(bb.xlen - extrude_h) < TOL, f"BB X length: expected {extrude_h}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"BB Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - base) < TOL, f"BB Z length: expected {base}, got {bb.zlen}"
    
        assert abs(bb.xmin - (-extrude_h)) < TOL, f"BB xmin: expected {-extrude_h}, got {bb.xmin}"
        assert abs(bb.xmax - 0.0) < TOL, f"BB xmax: expected 0.0, got {bb.xmax}"
        assert abs(bb.ymin - 0.0) < TOL, f"BB ymin: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - height) < TOL, f"BB ymax: expected {height}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - base) < TOL, f"BB zmax: expected {base}, got {bb.zmax}"
    
        # Volume: (1/2 * base * height) * extrude_h
        expected_vol = 0.5 * base * height * extrude_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-8, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Planar face count: triangular prism should have 5 planar faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 5, f"Planar faces: expected 5, got {planar_faces}"
    
        # Center of mass check (compute expected COM then rotate it)
        # Original COM of right-triangle prism with vertices at (0,0), (b,0), (0,h):
        # Triangle centroid at (b/3, h/3) and prism centroid in Z at (extrude_h/2).
        com0 = cq.Vector(base / 3.0, height / 3.0, extrude_h / 2.0)
        # Apply rotation: x'=-z, y'=y, z'=x for -90° about Y
        expected_com = cq.Vector(-com0.z, com0.y, com0.x)
    
        actual_com = cq.Shape.centerOfMass(solid)
        assert abs(actual_com.x - expected_com.x) < 1e-8, f"COM x: expected {expected_com.x}, got {actual_com.x}"
        assert abs(actual_com.y - expected_com.y) < 1e-8, f"COM y: expected {expected_com.y}, got {actual_com.y}"
        assert abs(actual_com.z - expected_com.z) < 1e-8, f"COM z: expected {expected_com.z}, got {actual_com.z}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00001977/gpt_generated.stl')
