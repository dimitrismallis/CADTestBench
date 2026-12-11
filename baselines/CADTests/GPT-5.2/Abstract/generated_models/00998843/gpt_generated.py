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
        L = 80.0
        W_base = 40.0
        W_top = 20.0
        H = 12.0
        hole_d = 12.0
        r = hole_d / 2.0
    
        x_offset_top = L / 2.0  # center of the upper tier in X
    
        # --- Step 1: Base rectangle sketch, extrude to height H (Z: 0..H) ---
        result = cq.Workplane("XY").rect(L, W_base).extrude(H)
    
        # --- Step 2: Top tier on the top face, extrude upward by H (Z: H..2H) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x_offset_top, 0)
            .rect(L, W_top)
            .extrude(H)
        )
    
        # --- Step 3: Through-hole at center of upper block; cut using an explicit cutter solid ---
        # Make a cylinder that spans well beyond the model in Z, then boolean cut it.
        cutter = (
            cq.Workplane("XY")
            .center(x_offset_top, 0)
            .circle(r)
            .extrude(3.0 * H)          # spans z=0..3H
            .translate((0, 0, -H))     # spans z=-H..2H (covers whole part 0..2H)
        )
        result = result.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_xlen = 1.5 * L
        exp_ylen = W_base
        exp_zlen = 2.0 * H
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Overall zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (2.0 * H)) < TOL, f"Overall zmax: expected {2.0*H}, got {bb.zmax}"
    
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        base_vol = L * W_base * H
        top_vol = L * W_top * H
        hole_vol = math.pi * (r ** 2) * (2.0 * H)
        exp_vol = base_vol + top_vol - hole_vol
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 0.01, (
            f"Volume: expected {exp_vol:.3f}, got {got_vol:.3f}"
        )
    
        cyl_faces = result.faces("%Cylinder")
        assert cyl_faces.size() == 1, f"Cylindrical faces (through-hole): expected 1, got {cyl_faces.size()}"
    
        cyl_face = cyl_faces.val()
        cyl_bb = cyl_face.BoundingBox()
        assert abs(cyl_bb.zmin - 0.0) < TOL, f"Hole zmin: expected 0.0, got {cyl_bb.zmin}"
        assert abs(cyl_bb.zmax - (2.0 * H)) < TOL, f"Hole zmax: expected {2.0*H}, got {cyl_bb.zmax}"
    
        cyl_c = cyl_face.CenterOfBoundBox()
        assert abs(cyl_c.x - x_offset_top) < TOL, f"Hole center X: expected {x_offset_top}, got {cyl_c.x}"
        assert abs(cyl_c.y - 0.0) < TOL, f"Hole center Y: expected 0.0, got {cyl_c.y}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998843/gpt_generated.stl')
