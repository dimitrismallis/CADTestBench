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
        L = 80.0   # overall length in X
        W = 50.0   # overall width in Y
        T = 6.0    # thickness in Z
    
        cut_sq = 8.0   # square cutout side length
        margin = 4.0   # distance from outer edges to cutout edges
    
        # Derived: centers of the corner cutout squares on the top face
        cx = (L / 2.0) - margin - (cut_sq / 2.0)
        cy = (W / 2.0) - margin - (cut_sq / 2.0)
        cut_centers = [(sx * cx, sy * cy) for sx in (-1, 1) for sy in (-1, 1)]
    
        # --- Step 1: Create a rectangular sketch and extrude to make a plate ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Step 2: Create four small square cutouts (through all) at each corner ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(cut_centers)
            .rect(cut_sq, cut_sq)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Centering check (should remain centered about origin)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected ~(0,0), got ({c.x},{c.y})"
        assert abs(c.z - (T / 2.0)) < TOL, f"Center Z: expected {T/2.0}, got {c.z}"
    
        # Volume check: base block minus 4 square-through cutouts
        base_vol = L * W * T
        cut_vol = 4.0 * (cut_sq * cut_sq * T)
        expected_vol = base_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Top & bottom faces should each have 1 outer wire + 4 inner wires (cutouts) => 5 wires total
        top_face = result.faces(">Z").val()
        bot_face = result.faces("<Z").val()
        assert len(top_face.Wires()) == 5, f"Top face wire count: expected 5 (1 outer + 4 cutouts), got {len(top_face.Wires())}"
        assert len(bot_face.Wires()) == 5, f"Bottom face wire count: expected 5 (1 outer + 4 cutouts), got {len(bot_face.Wires())}"
    
        # Vertical planar faces count:
        # - outer plate contributes 4 vertical planar faces
        # - 4 square through-cutouts contribute 4 walls each => 16 vertical planar faces
        vertical_planar_faces = result.faces("%Plane").faces("#Z").size()
        expected_total_vertical = 4 + 16
        assert vertical_planar_faces == expected_total_vertical, (
            f"Vertical planar faces (#Z): expected {expected_total_vertical} (4 outer + 16 cutout walls), got {vertical_planar_faces}"
        )
        outer_vertical_faces = result.faces("%Plane").faces("#Z").faces(">X or <X or >Y or <Y").size()
        assert outer_vertical_faces == 4, f"Outer vertical faces: expected 4, got {outer_vertical_faces}"
        hole_wall_faces = vertical_planar_faces - outer_vertical_faces
        assert hole_wall_faces == 16, f"Hole wall faces: expected 16, got {hole_wall_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670274/gpt_generated.stl')
