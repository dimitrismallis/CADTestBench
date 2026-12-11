import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L1 = 0.75
        W1 = 0.75
        H = 0.00195
    
        L2 = 0.281257
        W2 = 0.0625
    
        # --- Step 1: Main rectangle (thin plate) ---
        main = cq.Workplane("XY").box(L1, W1, H, centered=True)
    
        # --- Step 2: Secondary rectangle (tab) positioned on right edge, starting halfway up ---
        # Main right edge is at x = +L1/2.
        # Make tab's left face coincide with that: tab center x = L1/2 + L2/2.
        # "Starting halfway up its height" interpreted as starting halfway up the main plate in Y:
        # main spans y in [-W1/2, +W1/2], so halfway up from bottom is y=0.
        # Tab spans y in [0, W2], so tab center y = W2/2.
        tab_cx = (L1 / 2.0) + (L2 / 2.0)
        tab_cy = (W2 / 2.0)
        tab = cq.Workplane("XY").box(L2, W2, H, centered=True).translate((tab_cx, tab_cy, 0))
    
        # --- Step 3: Union into final solid ---
        result = main.union(tab)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents:
        # X: from -L1/2 to (L1/2 + L2) because tab extends to the right by L2 from the join plane
        expected_xlen = (L1 / 2.0 + L2) - (-L1 / 2.0)  # L1 + L2
        # Y: main already spans [-W1/2, +W1/2], which is larger than tab's [0, W2]
        expected_ylen = W1
        expected_zlen = H
    
        assert abs(bb.xlen - expected_xlen) < 1e-5, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < 1e-5, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < 1e-6, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Bounding box mins/maxs (stronger placement checks)
        assert abs(bb.xmin - (-L1/2.0)) < 1e-5, f"Xmin: expected {-L1/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - (L1/2.0 + L2)) < 1e-5, f"Xmax: expected {L1/2.0 + L2}, got {bb.xmax}"
        assert abs(bb.ymin - (-W1/2.0)) < 1e-5, f"Ymin: expected {-W1/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - ( W1/2.0)) < 1e-5, f"Ymax: expected { W1/2.0}, got {bb.ymax}"
    
        # Volume: sum of two prisms (no overlap volume; they meet on a face at x=+L1/2)
        expected_vol = (L1 * W1 * H) + (L2 * W2 * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Should be a single solid after union
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Face type sanity: only planar faces in this model
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all faces planar, got planes={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Topology: a union of two boxes that share a face yields 14 planar faces (6+6+4 - 2 internal removed?).
        # Empirically for coplanar face union: internal joining face disappears, but new perimeter adds 4 faces.
        # Expected: 10 faces for rectangular extrusion? Actually L-shape prism: top+bottom (2) + outer vertical faces (8) = 10.
        expected_faces = 10
        actual_faces = result.faces().size()
        assert actual_faces == expected_faces, f"Face count: expected {expected_faces}, got {actual_faces}"
    
        # Join-plane material check at x = +L1/2:
        # At point on join plane within the tab span (y=+W2/4), material should exist.
        # At point on join plane above tab span (y=+W1/2 - small), material should exist only for main, which also exists at that x.
        # More discriminating: just to the right of join plane, material exists only where tab exists.
        eps = 1e-6
        # Just right of the join plane, within tab's Y span -> inside
        assert solid.isInside((L1/2.0 + eps, W2/4.0, 0.0), tolerance=1e-7), (
            "Containment: expected inside just right of join plane within tab span, but point was outside"
        )
        # Just right of the join plane, below main center but outside tab span -> should be outside
        assert not solid.isInside((L1/2.0 + eps, -W2/2.0 - 0.01, 0.0), tolerance=1e-7), (
            "Containment: expected outside just right of join plane outside tab span, but point was inside"
        )
    
        # Center of mass should be shifted to +X and +Y (tab adds mass in +X and +Y)
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0, f"Center of mass X: expected > 0 due to right tab, got {com.x}"
        assert com.y > 0, f"Center of mass Y: expected > 0 due to tab at y>=0, got {com.y}"
        assert abs(com.z) < 1e-7, f"Center of mass Z: expected ~0 (symmetric about XY), got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00000960/gpt_generated.stl')
