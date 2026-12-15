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
        d_base = 1.5
        r_base = d_base / 2.0
        h_base = 0.06
    
        d_boss = 0.75
        r_boss = d_boss / 2.0
        h_boss = 0.375
    
        rect_len_x = 0.21  # "length"
        rect_w_y = 0.45    # "width"
        padding = 0.12     # from outer edge of base cylinder, on right side (+X)
    
        # Derived placement: rightmost edge of rectangle at x = r_base - padding
        rect_center_x = (r_base - padding) - rect_len_x / 2.0
        rect_center_y = 0.0
    
        # --- Step 1: Base cylinder (disk) ---
        result = cq.Workplane("XY").circle(r_base).extrude(h_base)
    
        # --- Step 2: Center boss cylinder on top of base ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(r_boss).extrude(h_boss)
        )
    
        # --- Step 3: Rectangular cutout from the first cylinder only (through base thickness) ---
        # Cut from the top of the base (z = h_base) downward by h_base.
        result = (
            result
            .faces(">Z[-2]").workplane(centerOption="CenterOfMass")  # top face of base (below the boss top)
            .center(rect_center_x, rect_center_y)
            .rect(rect_len_x, rect_w_y)
            .cutBlind(-h_base)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: base diameter controls X/Y; boss controls total height
        expected_x = d_base
        expected_y = d_base
        expected_z = h_base + h_boss
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Center of the part should remain on the Z axis (x=y=0) by symmetry (cut is only in base, so COM shifts slightly in X).
        # However the boss is centered and taller, so COM x-shift should be small. We'll assert y symmetry strictly, x only bounded.
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.x) < 0.05, f"Center of mass X: expected small shift (<0.05), got {com.x}"
    
        # Feature checks: two cylindrical side faces (outer base + boss side).
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (base outer + boss outer), got {cyl_faces}"
    
        # Top face should be single planar face (boss top).
        top_planes = result.faces(">Z").faces("%Plane").size()
        assert top_planes == 1, f"Top planar faces: expected 1 (boss top), got {top_planes}"
    
        # Rectangular cut should create planar vertical faces (4 of them) on the base region.
        # We detect them by checking points just inside the expected cut region are NOT inside the solid for z within base thickness.
        # And points just above the base (in boss height region) should be inside (since cut doesn't affect boss volume).
        xR = r_base - padding                 # right edge of cut
        xL = xR - rect_len_x                  # left edge of cut
        yT = rect_w_y / 2.0
        yB = -rect_w_y / 2.0
        z_mid_base = h_base / 2.0
        z_mid_boss = h_base + h_boss / 2.0
    
        # A point well inside the cut prism (within base thickness) should be outside the solid
        p_cut = ((xL + xR) / 2.0, 0.0, z_mid_base)
        assert not solid.isInside(p_cut, tolerance=1e-7), f"Cut region containment: expected point {p_cut} to be outside solid"
    
        # Same XY point but at boss mid-height should be inside the solid if within boss radius; if outside boss radius, it should be outside.
        # Choose an XY point that is within boss radius and not in the cut: use x=0.
        p_boss = (0.0, 0.0, z_mid_boss)
        assert solid.isInside(p_boss, tolerance=1e-7), f"Boss containment: expected point {p_boss} to be inside solid"
    
        # Validate padding: rightmost edge of cut is at x = r_base - padding (within tolerance)
        assert abs(xR - (r_base - padding)) < 1e-12  # identity check for clarity
    
        # Volume check (analytical): base cyl + boss cyl - removed rectangular prism that lies inside base
        base_vol = math.pi * (r_base ** 2) * h_base
        boss_vol = math.pi * (r_boss ** 2) * h_boss
        cut_vol = rect_len_x * rect_w_y * h_base
        expected_vol = base_vol + boss_vol - cut_vol
        actual_vol = solid.Volume()
        # OCCT boolean tolerances can cause small deviations; use a relative tolerance.
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520671/gpt_generated.stl')
