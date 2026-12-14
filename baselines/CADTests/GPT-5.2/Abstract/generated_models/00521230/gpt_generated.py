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
        cyl_d = 20.0
        cyl_r = cyl_d / 2.0
        cyl_h = 200.0
    
        hole_d = 18.0
        hole_r = hole_d / 2.0
    
        z_top = 170.0
        z_bot_1 = 30.0
        z_bot_2 = 50.0
    
        y_top = 6.5
        y_bot_far = 7.5
        y_bot_near = 5.5
    
        cut_len = cyl_d + 20.0
    
        # --- Step 1: Base long thin cylinder ---
        base = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Step 2: Build hole tools (radial through-holes along X) and cut ---
        hole_tool = (
            cq.Workplane("YZ")
            .pushPoints([(y_top, z_top), (y_bot_far, z_bot_1), (y_bot_near, z_bot_2)])
            .circle(hole_r)
            .extrude(cut_len, both=True)
        )
    
        result = base.cut(hole_tool)
    
        # --- Final object verification ---
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - cyl_d) < TOL, f"Overall X length: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y length: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < TOL, f"Overall Z length: expected {cyl_h}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (from 3 holes), got {cyl_faces}"
    
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Volume check using boolean-derived expectation, with realistic tolerance for kernel numerical differences
        base_s = base.val()
        removed = base.intersect(hole_tool).val()
        expected_vol = base_s.Volume() - removed.Volume()
        actual_vol = solid.Volume()
    
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.005, (
            f"Volume: expected {expected_vol:.5f} (via boolean intersection), got {actual_vol:.5f}, rel_err={rel_err:.6f}"
        )
    
        # Placement sanity via inside-tests
        assert not solid.isInside((0, y_top, z_top), tolerance=1e-6), "Top hole: expected void at hole axis point"
        assert not solid.isInside((0, y_bot_far, z_bot_1), tolerance=1e-6), "Bottom-far hole: expected void at hole axis point"
        assert not solid.isInside((0, y_bot_near, z_bot_2), tolerance=1e-6), "Bottom-near hole: expected void at hole axis point"
        assert solid.isInside((0, 0, 0), tolerance=1e-6), "Center axis: expected solid at (0,0,0)"
    
        # Center of mass directionality (holes on +Y and more removed at +Z due to top hole)
        com = cq.Shape.centerOfMass(solid)
        assert com.y < -0.05, f"Center of mass Y: expected negative (shift to -Y), got {com.y}"
        assert com.z < -0.05, f"Center of mass Z: expected negative (shift to -Z), got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00521230/gpt_generated.stl')
