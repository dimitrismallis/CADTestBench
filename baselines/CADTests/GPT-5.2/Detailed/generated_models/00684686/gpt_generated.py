import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 0.231564
        W = 0.028954
        H = 0.926255
    
        hole_L = 0.12897
        hole_depth_z = 0.479215
        gap_bottom = 0.005463
    
        # Use ~1/4 of plate width for hole width (prompt gave no feasible Y size)
        hole_W = W / 4.0
    
        translate_vec = (-0.050509, -0.014477, 0.286873)
    
        # --- Step 1: Base plate ---
        plate = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Pocket spanning z in [gap_bottom, gap_bottom + hole_depth_z] ---
        offset_from_top = -(H - (gap_bottom + hole_depth_z))
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass", offset=offset_from_top)
            .rect(hole_L, hole_W)
            .cutBlind(hole_depth_z)  # downwards (-Z) from the internal plane
        )
    
        # --- Step 3: Translate final part ---
        result = result.translate(translate_vec)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Bounding box placement after translation
        exp_xmin = -L / 2.0 + translate_vec[0]
        exp_xmax =  L / 2.0 + translate_vec[0]
        exp_ymin = -W / 2.0 + translate_vec[1]
        exp_ymax =  W / 2.0 + translate_vec[1]
        exp_zmin = 0.0 + translate_vec[2]
        exp_zmax = H + translate_vec[2]
    
        assert abs(bb.xmin - exp_xmin) < TOL, f"bb.xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < TOL, f"bb.xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - exp_ymin) < TOL, f"bb.ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < TOL, f"bb.ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - exp_zmin) < TOL, f"bb.zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < TOL, f"bb.zmax: expected {exp_zmax}, got {bb.zmax}"
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Pocket should introduce internal planar faces (bottom + 4 walls)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 11, f"Planar faces: expected 11 (6 external + 5 pocket), got {plane_faces}"
    
        # Volume check (looser tolerance due to kernel tolerances / ambiguous hole_W assumption)
        base_vol = L * W * H
        pocket_vol = hole_L * hole_W * hole_depth_z
        expected_vol = base_vol - pocket_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol else 0.0
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err})"
        )
    
        # Functional void/material checks using point containment
        x0, y0, z0 = translate_vec
    
        # In gap region below pocket: should be solid
        p_gap = (x0, y0, z0 + gap_bottom / 2.0)
        assert solid.isInside(p_gap, tolerance=1e-7), (
            f"Gap material check: expected point {p_gap} inside solid, but it was not."
        )
    
        # In pocket region: should be void
        p_void = (x0, y0, z0 + gap_bottom + hole_depth_z / 2.0)
        assert not solid.isInside(p_void, tolerance=1e-7), (
            f"Pocket void check: expected point {p_void} outside solid (void), but it was inside."
        )
    
        # Above pocket: should be solid
        z_above = gap_bottom + hole_depth_z + (H - (gap_bottom + hole_depth_z)) / 2.0
        p_above = (x0, y0, z0 + z_above)
        assert solid.isInside(p_above, tolerance=1e-7), (
            f"Above-pocket material check: expected point {p_above} inside solid, but it was not."
        )
    
        # Line intersection sanity: through pocket center along Z should intersect at least 4 faces
        # (enter outer bottom, enter cavity, exit cavity, exit outer top)
        faces_hit = solid.facesIntersectedByLine(point=(x0, y0, z0 + H / 2.0), axis=(0, 0, 1), tol=1e-6)
        assert len(faces_hit) >= 4, f"facesIntersectedByLine: expected >=4 hits through cavity, got {len(faces_hit)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00684686/gpt_generated.stl')
