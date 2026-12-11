import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (model units)
        W = 0.5
        H = 0.433013
        corner_cut = 0.125
        top_thk = 0.125
    
        hex_diam = 0.5
        hex_r = hex_diam / 2.0
        col_h = 0.75
    
        # Ensure the hex centers are placed symmetrically and remain on the plate
        margin = 0.01
        hex_center_x = (W / 2.0) - (hex_r + margin)  # inset from plate end by margin
    
        # --- Step 1: Octagonal surface (rectangle with corner right-triangle cutouts = chamfers) ---
        oct_sk = cq.Sketch().rect(W, H).vertices().chamfer(corner_cut)
        top = cq.Workplane("XY").placeSketch(oct_sk).extrude(top_thk)
    
        # --- Step 2: Two hex columns on opposite ends of the top face ---
        result = (
            top
            .faces(">Z").workplane(centerOption="CenterOfBoundBox")
            .pushPoints([(hex_center_x, 0.0), (-hex_center_x, 0.0)])
            .polygon(6, hex_diam)
            .extrude(col_h)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents dominated by hex columns (they extend farther than the octagonal plate in X and Y)
        expected_xlen = 2.0 * (hex_center_x + hex_r)
        expected_ylen = 2.0 * hex_r
        expected_zlen = top_thk + col_h
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z: expected {expected_zlen}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - expected_zlen) < TOL, f"Z max: expected {expected_zlen}, got {bb.zmax}"
    
        # The bottom face bbox should still be the original rectangle (chamfers don't change bbox)
        bot_face = result.faces("<Z").val()
        bot_bb = bot_face.BoundingBox()
        assert abs(bot_bb.xlen - W) < TOL, f"Bottom face X bbox: expected {W}, got {bot_bb.xlen}"
        assert abs(bot_bb.ylen - H) < TOL, f"Bottom face Y bbox: expected {H}, got {bot_bb.ylen}"
    
        # Single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: octagon prism + 2 hex prisms
        rect_area = W * H
        tri_area = 0.5 * corner_cut * corner_cut
        oct_area = rect_area - 4.0 * tri_area
        top_vol = oct_area * top_thk
    
        hex_area = (3.0 * math.sqrt(3.0) / 2.0) * (hex_r ** 2)
        col_vol = hex_area * col_h
        expected_vol = top_vol + 2.0 * col_vol
    
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Symmetry: model should be centered about X=0, Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 5e-4, f"COM X: expected ~0, got {com.x}"
        assert abs(com.y) < 5e-4, f"COM Y: expected ~0, got {com.y}"
    
        # Two topmost faces at zmax (tops of the columns)
        top_faces = result.faces(">Z").vals()
        assert len(top_faces) == 2, f"Topmost faces count: expected 2, got {len(top_faces)}"
        for i, f in enumerate(top_faces):
            fbb = f.BoundingBox()
            assert abs(fbb.zmax - expected_zlen) < TOL, f"Top face {i} zmax: expected {expected_zlen}, got {fbb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998698/gpt_generated.stl')
