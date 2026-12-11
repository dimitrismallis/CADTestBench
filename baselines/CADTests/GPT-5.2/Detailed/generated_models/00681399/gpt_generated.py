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
        block_len = 0.990099   # X
        block_wid = 0.415842   # Y
        block_h   = 0.990099   # Z
    
        hole_d = 0.471867
        pipe_od = 0.517113
        pipe_h  = 0.334158
    
        tx, ty, tz = (0.0, -0.207921, 0.025308)
    
        # --- Step 1: Base rectangular block (centered on origin) ---
        result = cq.Workplane("XY").box(block_len, block_wid, block_h, centered=True)
    
        # --- Step 2: Through circular hole from top face (cut through block) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(hole_d)
        )
    
        # --- Step 3: Annulus on top face (outer circle minus inner circle) and extrude up as hollow pipe ---
        annulus_sk = (
            cq.Sketch()
            .circle(pipe_od / 2.0)
            .circle(hole_d / 2.0, mode="s")
        )
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .placeSketch(annulus_sk)
            .extrude(pipe_h, combine=True)
        )
    
        # --- Step 4: Translate the entire assembly ---
        result = result.translate((tx, ty, tz))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        exp_x = max(block_len, pipe_od)
        exp_y = max(block_wid, pipe_od)
        exp_z = block_h + pipe_h
        assert abs(bb.xlen - exp_x) < TOL, f"BB X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BB Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BB Z length: expected {exp_z}, got {bb.zlen}"
    
        # BB center after translation: Z center is tz + pipe_h/2 (since extents are asymmetric upward by pipe_h)
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        exp_cx, exp_cy, exp_cz = tx, ty, tz + pipe_h / 2.0
        assert abs(cx - exp_cx) < TOL, f"BB center X: expected {exp_cx}, got {cx}"
        assert abs(cy - exp_cy) < TOL, f"BB center Y: expected {exp_cy}, got {cy}"
        assert abs(cz - exp_cz) < TOL, f"BB center Z: expected {exp_cz}, got {cz}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check (block - hole_through_block + ring_extrusion)
        block_vol = block_len * block_wid * block_h
        hole_area = math.pi * (hole_d / 2.0) ** 2
        hole_vol = hole_area * block_h
        ring_area = math.pi * ((pipe_od / 2.0) ** 2 - (hole_d / 2.0) ** 2)
        ring_vol = ring_area * pipe_h
        exp_vol = block_vol - hole_vol + ring_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / max(exp_vol, 1e-12) < 0.01, (
            f"Volume: expected {exp_vol}, got {actual_vol}"
        )
    
        # Cylindrical faces: inner hole wall (in block) + inner pipe wall (in pipe) + outer pipe wall => at least 3
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected >=3, got {cyl_faces}"
    
        # Containment tests
        r_mid = (hole_d / 2.0 + pipe_od / 2.0) / 2.0
        pt_ring = (tx + r_mid, ty, tz + block_h / 2.0 + pipe_h / 2.0)
        assert solid.isInside(pt_ring, tolerance=1e-6), (
            f"Pipe ring containment: expected point {pt_ring} inside solid, but it is outside"
        )
        pt_bore = (tx, ty, tz + block_h / 2.0 + pipe_h / 2.0)
        assert not solid.isInside(pt_bore, tolerance=1e-6), (
            f"Pipe bore containment: expected point {pt_bore} NOT inside solid, but it is inside"
        )
    
        # Z min/max sanity
        exp_zmin = -block_h / 2.0 + tz
        exp_zmax = block_h / 2.0 + pipe_h + tz
        assert abs(bb.zmin - exp_zmin) < TOL, f"BB zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"BB zmax: expected {exp_zmax}, got {bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681399/gpt_generated.stl')
