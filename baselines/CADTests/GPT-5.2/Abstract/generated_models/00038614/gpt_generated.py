import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_size = 100.0     # overall X and Y
        frame_width = 10.0     # ring wall thickness in X/Y
        thickness = 8.0        # Z thickness
    
        assert outer_size > 0
        assert thickness > 0
        assert 0 < frame_width < outer_size / 2.0
    
        inner_size = outer_size - 2.0 * frame_width
    
        # --- Step 1: Outer square plate (as a box) ---
        result = cq.Workplane("XY").box(outer_size, outer_size, thickness, centered=True)
    
        # --- Step 2: Cut inner square window (through all) to form a frame ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - outer_size) < TOL, f"Overall X: expected {outer_size}, got {bb.xlen}"
        assert abs(bb.ylen - outer_size) < TOL, f"Overall Y: expected {outer_size}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # Centering checks (should be centered at origin due to centered=True box and symmetric cut)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x:.4f}, {c.y:.4f}, {c.z:.4f})"
        )
    
        # Volume check (outer box minus inner box)
        expected_vol = (outer_size * outer_size - inner_size * inner_size) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Topology sanity checks:
        # This square frame has 10 planar faces:
        # - 2 horizontal faces (top and bottom)
        # - 4 outer vertical faces
        # - 4 inner vertical faces (around the window)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar face count: expected 10, got {planar_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Exactly one solid body
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00038614/gpt_generated.stl')
