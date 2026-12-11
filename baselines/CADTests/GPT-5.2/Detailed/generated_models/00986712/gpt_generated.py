import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 0.875   # length (X)
        W = 0.15    # width  (Y)
        H = 1.5     # height (Z)
    
        fillet_r_req = 0.25
        hole_d = 0.3
        pad = -0.639071
    
        # --- Clamp fillet radius to feasible value for given rectangle ---
        fillet_r_max = min(L / 2.0, W / 2.0) - 1e-4
        fillet_r = min(fillet_r_req, fillet_r_max)
        assert fillet_r > 0, "Computed fillet radius must be positive after clamping."
    
        # --- Hole placement (interpret padding as shrinking the layout span) ---
        usable_L = L + pad
        _usable_H = H + pad  # included per spec narrative; not directly needed for top-face 2D hole placement
    
        x_off = max(0.01, abs(usable_L) / 2.0)
        x_off = min(x_off, L / 2.0 - 0.01)
    
        y_edge = W / 2.0
        y_in = max(0.01, min(0.03, y_edge - 0.005))
        y_hole = y_edge - y_in
    
        hole_pts = [(-L / 2 + x_off, y_hole), (L / 2 - x_off, y_hole)]
    
        # --- Step 1-2: Sketch rectangle and round the two corners on the +Y long edge ---
        # Use Sketch assemble to ensure a single face is produced for extrusion.
        sk = (
            cq.Sketch()
            .rect(L, W)
            .vertices(">Y")
            .fillet(fillet_r)
            .assemble()
        )
    
        # --- Step 3: Extrude ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(H)
    
        # --- Step 4: Cut two through holes from the top face using cutThruAll (robust single-solid cut) ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .circle(hole_d / 2.0)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Overall dimensions preserved
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Extrusion placement
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # Holes present: 2 cylindrical faces (one per hole)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 2, f"Cylindrical faces (holes): expected 2, got {cyl_faces}"
    
        # Hole void / nearby material checks
        for (hx, hy) in hole_pts:
            p_void = (hx, hy, H / 2.0)
            assert not solid.isInside(p_void, tolerance=1e-6), (
                f"Hole void containment: expected point {p_void} outside solid (in hole), got inside"
            )
            p_mat = (hx, hy - 0.05, H / 2.0)
            assert solid.isInside(p_mat, tolerance=1e-6), (
                f"Material containment near hole: expected point {p_mat} inside solid, got outside"
            )
    
        # Volume bounds
        prism_vol = L * W * H
        holes_vol = 2.0 * math.pi * (hole_d / 2.0) ** 2 * H
        expected_upper = prism_vol - holes_vol
        actual_vol = solid.Volume()
        assert actual_vol < expected_upper + 1e-6, (
            f"Volume upper bound: expected <{expected_upper:.6f}, got {actual_vol:.6f}"
        )
        assert actual_vol > 0.25 * prism_vol, (
            f"Volume lower bound: expected >{0.25*prism_vol:.6f}, got {actual_vol:.6f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00986712/gpt_generated.stl')
