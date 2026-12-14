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
        # --- Parameters (as given, with small design margins to satisfy "holes not touch any edge") ---
        L = 0.03547        # overall length (X)
        W = 1.27689        # overall width  (Y)
        H = 0.14188        # overall height (Z)
    
        hole_L_nom = 0.03547    # requested approx; we will reduce slightly to avoid touching X edges
        hole_W = 0.5677508
        padding = 0.047292
    
        y_offset = 0.111555
    
        # Ensure holes don't touch plate edges in X: introduce small margin on each side
        x_edge_margin = 0.001  # small but non-zero in same units
        hole_L = min(hole_L_nom, L - 2.0 * x_edge_margin)
        assert hole_L > 0, "Computed hole_L must be positive"
    
        # --- Step 1: Base thin plate (extruded rectangle) ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Two symmetric rectangular through-holes (do not touch any edge) ---
        hole_center_y = (padding / 2.0) + (hole_W / 2.0)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(0.0, +hole_center_y), (0.0, -hole_center_y)])
            .rect(hole_L, hole_W)
            .cutThruAll()
        )
    
        # --- Step 3: Translate final part (Y offset + center in Z) ---
        bb_pre = result.val().BoundingBox()
        z_shift = -0.5 * (bb_pre.zmin + bb_pre.zmax)
        result = result.translate((0.0, y_offset, z_shift))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Translation checks
        y_center = 0.5 * (bb.ymin + bb.ymax)
        z_center = 0.5 * (bb.zmin + bb.zmax)
        assert abs(y_center - y_offset) < TOL, f"Y center: expected {y_offset}, got {y_center}"
        assert abs(z_center - 0.0) < TOL, f"Z center: expected 0.0, got {z_center}"
    
        # Single solid now expected
        nsol = result.solids().size()
        assert nsol == 1, f"Solids: expected 1 (holes not splitting body), got {nsol}"
    
        # Hole spacing and margins in Y
        gap_between_holes = 2 * hole_center_y - hole_W
        assert gap_between_holes > 0, f"Hole gap must be positive: expected >0, got {gap_between_holes}"
        assert abs(gap_between_holes - padding) < TOL, f"Hole gap: expected {padding}, got {gap_between_holes}"
    
        edge_margin_y = (W / 2.0) - (hole_center_y + hole_W / 2.0)
        assert edge_margin_y > 0, f"Holes must not touch Y edges: expected margin >0, got {edge_margin_y}"
    
        # Hole does not touch X edges
        edge_margin_x = (L / 2.0) - (hole_L / 2.0)
        assert edge_margin_x > 0, f"Holes must not touch X edges: expected margin >0, got {edge_margin_x}"
        assert abs(edge_margin_x - x_edge_margin) < 5*TOL, (
            f"X edge margin: expected ~{x_edge_margin}, got {edge_margin_x}"
        )
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Volume check: base minus two through-hole volumes (using adjusted hole_L)
        base_vol = L * W * H
        hole_vol_each = hole_L * hole_W * H
        expected_vol = base_vol - 2.0 * hole_vol_each
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 2e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Containment checks using isInside()
        x_test = 0.0  # now safe since hole doesn't reach X edges
        z_test = 0.0
    
        p_web = (x_test, y_offset + 0.0, z_test)
        assert solid.isInside(p_web, tolerance=1e-8), f"Containment: expected web point {p_web} inside solid"
    
        p_h1 = (x_test, y_offset + hole_center_y, z_test)
        p_h2 = (x_test, y_offset - hole_center_y, z_test)
        assert not solid.isInside(p_h1, tolerance=1e-8), f"Containment: expected hole1 point {p_h1} outside solid"
        assert not solid.isInside(p_h2, tolerance=1e-8), f"Containment: expected hole2 point {p_h2} outside solid"
    
        # Near outer Y edges should be inside
        p_edge_pos = (x_test, y_offset + (W / 2.0) - 0.1 * edge_margin_y, z_test)
        p_edge_neg = (x_test, y_offset - (W / 2.0) + 0.1 * edge_margin_y, z_test)
        assert solid.isInside(p_edge_pos, tolerance=1e-8), f"Containment: expected near +Y edge point {p_edge_pos} inside solid"
        assert solid.isInside(p_edge_neg, tolerance=1e-8), f"Containment: expected near -Y edge point {p_edge_neg} inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00521437/gpt_generated.stl')
