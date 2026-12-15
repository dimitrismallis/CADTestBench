import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 50.0          # base square side length
        H = 20.0          # extrusion height
        s = L / 5.0       # small square side length (1/5 size)
    
        # --- Step 1: Base square prism (sketch on XY, extrude along +Z) ---
        result = cq.Workplane("XY").rect(L, L).extrude(H)
    
        # --- Step 2: Small square at top-right corner, top-right corners touching ---
        cx = L / 2.0 - s / 2.0
        cy = L / 2.0 - s / 2.0
    
        # --- Step 3: Negative extrude (cut) the small square down through the full height ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cx, cy)
            .rect(s, s)
            .cutBlind(-H)  # downward
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should remain the base prism
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - L) < TOL, f"Y length: expected {L}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z length: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Volume check: base minus removed corner chunk (s*s*H)
        expected_vol = (L * L * H) - (s * s * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Exactly one face at max Z, and it is planar
        top_faces = result.faces(">Z").vals()
        assert len(top_faces) == 1, f"Top faces at max Z: expected 1, got {len(top_faces)}"
        assert result.faces(">Z").faces("%Plane").size() == 1, (
            f"Top face type: expected planar, got planar-count {result.faces('>Z').faces('%Plane').size()}"
        )
    
        # Interior cut wall location checks:
        # For the removed top-right square of side s:
        # left wall of cut is at x = +L/2 - s, and bottom wall is at y = +L/2 - s.
        x_cut = L / 2.0 - s
        y_cut = L / 2.0 - s
    
        # Find planar faces perpendicular to X, excluding the two outer side faces near x=±L/2
        x_perp_faces = result.faces("%Plane").faces("#X").vals()
        assert len(x_perp_faces) >= 2, f"Planar faces #X: expected >=2, got {len(x_perp_faces)}"
        x_candidates = []
        for f in x_perp_faces:
            x = f.CenterOfBoundBox().x
            if abs(abs(x) - (L / 2.0)) > 1.0:  # not an exterior side face
                x_candidates.append(x)
        assert len(x_candidates) >= 1, f"Interior #X planar faces: expected >=1, got {len(x_candidates)}"
        min_dx = min(abs(x - x_cut) for x in x_candidates)
        assert min_dx < TOL, f"Cut wall X at {x_cut}: expected interior planar face near this x, min deviation {min_dx}"
    
        # Similar for Y
        y_perp_faces = result.faces("%Plane").faces("#Y").vals()
        assert len(y_perp_faces) >= 2, f"Planar faces #Y: expected >=2, got {len(y_perp_faces)}"
        y_candidates = []
        for f in y_perp_faces:
            y = f.CenterOfBoundBox().y
            if abs(abs(y) - (L / 2.0)) > 1.0:
                y_candidates.append(y)
        assert len(y_candidates) >= 1, f"Interior #Y planar faces: expected >=1, got {len(y_candidates)}"
        min_dy = min(abs(y - y_cut) for y in y_candidates)
        assert min_dy < TOL, f"Cut wall Y at {y_cut}: expected interior planar face near this y, min deviation {min_dy}"
    
        # Center of mass should shift to negative X and negative Y due to removal at +X,+Y corner
        com = cq.Shape.centerOfMass(solid)
        assert com.x < -TOL, f"Center of mass X: expected negative shift, got {com.x}"
        assert com.y < -TOL, f"Center of mass Y: expected negative shift, got {com.y}"
        assert abs(com.z - H / 2.0) < TOL, f"Center of mass Z: expected ~{H/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520976/gpt_generated.stl')
