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
        # --- Parameters (mm) ---
        L = 120.0   # plate length (X)
        W = 60.0    # plate width  (Y)
        T = 6.0     # plate thickness (Z)
    
        hole_d = 8.0
        hole_r = hole_d / 2.0
    
        # Holes near the top-left corner (-X, +Y), arranged along length (+X)
        margin_x = 14.0
        margin_y = 12.0
        pitch_x = 14.0
    
        x0 = -L / 2 + margin_x
        y0 = +W / 2 - margin_y
        hole_centers = [(x0 + i * pitch_x, y0) for i in range(3)]
    
        # --- Step 1: Rectangular plate ---
        result = cq.Workplane("XY").box(L, W, T, centered=True)
    
        # --- Step 2: Three through-holes ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_centers)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Single solid check
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: each through-hole contributes one cylindrical face
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (one per hole), got {cyl_faces}"
    
        # Robust hole presence + approximate diameter check using isInside at mid-thickness
        # - center should be void (outside solid)
        # - point just inside the radius should be void
        # - point just outside the radius should be solid (material)
        zmid = 0.0
        for i, (hx, hy) in enumerate(hole_centers):
            p_center = (hx, hy, zmid)
            p_inside_r = (hx + 0.90 * hole_r, hy, zmid)
            p_outside_r = (hx + 1.10 * hole_r, hy, zmid)
    
            inside_center = solid.isInside(p_center, tolerance=1e-6)
            inside_inside_r = solid.isInside(p_inside_r, tolerance=1e-6)
            inside_outside_r = solid.isInside(p_outside_r, tolerance=1e-6)
    
            assert inside_center is False, (
                f"Hole {i} void at center {p_center}: expected outside solid (void), got inside={inside_center}"
            )
            assert inside_inside_r is False, (
                f"Hole {i} void at r*0.90 point {p_inside_r}: expected outside solid (void), got inside={inside_inside_r}"
            )
            assert inside_outside_r is True, (
                f"Hole {i} material at r*1.10 point {p_outside_r}: expected inside solid (material), got inside={inside_outside_r}"
            )
    
        # Check a point far from holes is inside the plate
        safe_pt = (-L/2 + 5.0, -W/2 + 5.0, 0.0)
        assert solid.isInside(safe_pt, tolerance=1e-6) is True, (
            f"Material containment at {safe_pt}: expected inside solid, got outside"
        )
    
        # Intended placement: near top-left region
        for i, (hx, hy) in enumerate(hole_centers):
            assert hx < 0.0, f"Hole {i} X position: expected near left side (x<0), got x={hx}"
            assert hy > 0.0, f"Hole {i} Y position: expected near top side (y>0), got y={hy}"
    
        # Volume check: plate volume minus 3 cylindrical holes
        expected_vol = (L * W * T) - (3.0 * math.pi * (hole_r ** 2) * T)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}, rel_err={rel_err:.4f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00984033/gpt_generated.stl')
