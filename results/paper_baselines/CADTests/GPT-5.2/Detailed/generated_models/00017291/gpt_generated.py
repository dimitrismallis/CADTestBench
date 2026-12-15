import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 0.747683  # cube side length
        tri_leg = 0.498375  # right triangle legs (base length and height)
        prism_h = L  # extrusion length equals cube length
    
        # --- Step 1: Cube (centered at origin) ---
        cube = cq.Workplane("XY").box(L, L, L, centered=True)
    
        # --- Step 2: Right triangular prism (triangle in XY, extruded in +Z) ---
        prism_local = (
            cq.Workplane("XY")
            .polyline([(0.0, 0.0), (tri_leg, 0.0), (0.0, tri_leg)])
            .close()
            .extrude(prism_h)  # z: 0 -> L
        )
    
        # --- Step 3: Position prism so two edges align with cube edges and they touch ---
        # Align triangle right angle to cube's top corner in XY, and align Z spans.
        prism = prism_local.translate((L / 2.0, L / 2.0, -L / 2.0))
    
        # Combine; touching-only may stay as 2 solids.
        result = cube.union(prism)
    
        # --- Final object verification ---
        solid_or_compound = result.val()
        bb = solid_or_compound.BoundingBox()
    
        # Overall bounding box expectations
        exp_xlen = L + tri_leg
        exp_ylen = L + tri_leg
        exp_zlen = L
        assert abs(bb.xlen - exp_xlen) < 1e-5, f"X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < 1e-5, f"Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < 1e-5, f"Z length: expected {exp_zlen}, got {bb.zlen}"
    
        assert abs(bb.xmin - (-L / 2.0)) < 1e-5, f"xmin: expected {-L/2.0}, got {bb.xmin}"
        assert abs(bb.ymin - (-L / 2.0)) < 1e-5, f"ymin: expected {-L/2.0}, got {bb.ymin}"
        assert abs(bb.zmin - (-L / 2.0)) < 1e-5, f"zmin: expected {-L/2.0}, got {bb.zmin}"
        assert abs(bb.xmax - (L / 2.0 + tri_leg)) < 1e-5, f"xmax: expected {L/2.0 + tri_leg}, got {bb.xmax}"
        assert abs(bb.ymax - (L / 2.0 + tri_leg)) < 1e-5, f"ymax: expected {L/2.0 + tri_leg}, got {bb.ymax}"
        assert abs(bb.zmax - (L / 2.0)) < 1e-5, f"zmax: expected {L/2.0}, got {bb.zmax}"
    
        # Solid count
        nsol = result.solids().size()
        assert nsol == 2, f"Solids: expected 2 (touching bodies may not fuse), got {nsol}"
    
        # Volume: sum of both solids equals cube + prism
        cube_vol = L ** 3
        prism_vol = 0.5 * tri_leg * tri_leg * prism_h
        exp_vol = cube_vol + prism_vol
        got_vol = sum(s.Volume() for s in result.solids().vals())
        assert abs(got_vol - exp_vol) / exp_vol < 1e-6, f"Total volume: expected {exp_vol}, got {got_vol}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Touch condition around interface plane z=+L/2:
        # Choose a point inside triangle footprint: offsets a and b with a+b < tri_leg.
        a = 0.10 * tri_leg
        b = 0.10 * tri_leg
        shared_x = L / 2.0 + a
        shared_y = L / 2.0 + b
        p_below = (shared_x, shared_y, L / 2.0 - 1e-4)  # in cube
        p_above = (shared_x, shared_y, L / 2.0 + 1e-4)  # in prism
        assert solid_or_compound.isInside(p_below, tolerance=1e-7), (
            f"Touch test: expected point below interface inside model, point={p_below}"
        )
        assert solid_or_compound.isInside(p_above, tolerance=1e-7), (
            f"Touch test: expected point above interface inside model, point={p_above}"
        )
    
        # Confirm prism does not cover entire top face (point above top near origin should be outside)
        p_outside_prism = (0.0, 0.0, L / 2.0 + 1e-4)
        assert not solid_or_compound.isInside(p_outside_prism, tolerance=1e-7), (
            f"Prism footprint test: expected point outside (no prism there), point={p_outside_prism}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00017291/gpt_generated.stl')
