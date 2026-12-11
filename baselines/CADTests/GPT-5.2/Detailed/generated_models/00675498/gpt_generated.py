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
        rect_len = 0.75
        rect_wid = 0.664347
    
        trap_h = 0.374227
        trap_base_short = 0.280836
        trap_base_long = 0.562673  # attaches to rectangle end
    
        extrude_depth = 0.664347
    
        # --- Step 1: Define key coordinates for the composite 2D footprint ---
        xL = -rect_len / 2.0
        x_attach = rect_len / 2.0
        xR = x_attach + trap_h
    
        yRect = rect_wid / 2.0
        yL = trap_base_long / 2.0
        yS = trap_base_short / 2.0
    
        # Sanity: trapezoid long base must fit within rectangle width (so union outline is simple)
        assert yL <= yRect + 1e-9, "Trapezoid long base must be within rectangle width for this outline construction"
    
        # --- Step 2: Create a single closed outline wire for the union shape ---
        # Outline (clockwise):
        # (xL,-yRect) -> (xL,+yRect) -> (x_attach,+yRect) -> (x_attach,+yL) -> (xR,+yS)
        # -> (xR,-yS) -> (x_attach,-yL) -> (x_attach,-yRect) -> back to (xL,-yRect)
        profile = (
            cq.Workplane("XY")
            .moveTo(xL, -yRect)
            .lineTo(xL,  yRect)
            .lineTo(x_attach,  yRect)
            .lineTo(x_attach,  yL)
            .lineTo(xR,  yS)
            .lineTo(xR, -yS)
            .lineTo(x_attach, -yL)
            .lineTo(x_attach, -yRect)
            .close()
        )
    
        # --- Step 3: Extrude to depth to form the solid ---
        result = profile.extrude(extrude_depth)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xlen = rect_len + trap_h
        expected_ylen = rect_wid
        expected_zlen = extrude_depth
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Should start at Z=0 and be centered on Y=0
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_depth) < TOL, f"Z max: expected {extrude_depth}, got {bb.zmax}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected ~0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Volume = (area rectangle + area trapezoid) * depth (trapezoid attached without overlap beyond the shared base line)
        area_rect = rect_len * rect_wid
        area_trap = (trap_base_short + trap_base_long) * 0.5 * trap_h
        expected_vol = (area_rect + area_trap) * extrude_depth
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Extrusion of a polygon: all planar, no cylinders
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        n_faces = result.faces().size()
        n_planar = result.faces("%Plane").size()
        assert n_faces == n_planar, f"Planar faces: expected all planar ({n_faces}), got {n_planar}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Basic containment checks
        midz = extrude_depth / 2.0
        assert solid.isInside((0.0, 0.0, midz), tolerance=1e-6), "Containment: expected point inside rectangle region"
        assert solid.isInside((x_attach + 0.75 * trap_h, 0.0, midz), tolerance=1e-6), "Containment: expected point inside trapezoid region"
        assert not solid.isInside((xR + 1e-2, 0.0, midz), tolerance=1e-6), "Containment: expected point outside beyond trapezoid +X extent"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00675498/gpt_generated.stl')
