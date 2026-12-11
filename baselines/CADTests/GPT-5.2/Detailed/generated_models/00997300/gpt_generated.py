import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        H = 0.375
        D = 1.5
        R = D / 2
    
        center_hole_d = 0.1875
        small_hole_d = 0.1125
        bolt_circle_r = 0.24375
        small_hole_count = 3
    
        # --- Step 1: Base cylinder ---
        result = cq.Workplane("XY").cylinder(H, R)
    
        # --- Step 2: Central through-hole (through all) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(center_hole_d)
    
        # --- Step 3: Three small through-holes in triangular (120°) pattern ---
        start_angle_deg = 90.0
        pts = []
        for i in range(small_hole_count):
            ang = math.radians(start_angle_deg + i * 360.0 / small_hole_count)
            pts.append((bolt_circle_r * math.cos(ang), bolt_circle_r * math.sin(ang)))
    
        result = (
            result.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(small_hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - D) < TOL, f"Overall X length: expected {D}, got {bb.xlen}"
        assert abs(bb.ylen - D) < TOL, f"Overall Y length: expected {D}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        # Centering checks
        c = solid.Center()
        assert abs(c.x) < TOL, f"Solid center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Solid center Y: expected 0, got {c.y}"
        assert abs(c.z) < TOL, f"Solid center Z: expected 0, got {c.z}"
    
        # Expect 1 solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Face type checks
        # Cylindrical faces: outer OD + center hole + 3 small holes
        expected_cyl_faces = 1 + 1 + small_hole_count
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == expected_cyl_faces, (
            f"Cylindrical faces: expected {expected_cyl_faces} (outer+holes), got {cyl_faces}"
        )
    
        # Planar faces: top & bottom annular faces
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top/bottom), got {plane_faces}"
    
        # Hole presence checks using point containment.
        # For a through hole, points along its axis within the height should be OUTSIDE solid (void).
        z_test = 0.0  # mid-height
        for idx, (x, y) in enumerate(pts):
            # Ensure the hole center is within the outer cylinder
            r_xy = math.hypot(x, y)
            assert r_xy < R - 1e-6, f"Small hole #{idx} radius: expected < {R}, got {r_xy}"
    
            # Hole axis point should be void => not inside
            inside_at_axis = solid.isInside((x, y, z_test), tolerance=1e-6)
            assert inside_at_axis is False, (
                f"Small hole #{idx} void check at axis: expected False (void), got {inside_at_axis}"
            )
    
            # A nearby point offset radially outward from the hole should be solid (material).
            # Move outward by (hole radius + small margin), but keep inside the outer cylinder.
            margin = 0.02
            step = (small_hole_d / 2) + margin
            ux, uy = (x / r_xy, y / r_xy) if r_xy > 0 else (1.0, 0.0)
            x_mat = x + ux * step
            y_mat = y + uy * step
            # Ensure this point is still within the outer cylinder radius
            assert math.hypot(x_mat, y_mat) < R - 1e-6, (
                f"Material test point for small hole #{idx} out of bounds: "
                f"expected radius < {R}, got {math.hypot(x_mat, y_mat)}"
            )
            inside_material = solid.isInside((x_mat, y_mat, z_test), tolerance=1e-6)
            assert inside_material is True, (
                f"Small hole #{idx} material check near hole: expected True (material), got {inside_material}"
            )
    
        # Central hole void check
        assert solid.isInside((0, 0, z_test), tolerance=1e-6) is False, (
            "Central hole void check at axis: expected False (void), got True"
        )
    
        # Volume check (analytic)
        base_vol = math.pi * (R**2) * H
        center_hole_vol = math.pi * (center_hole_d / 2) ** 2 * H
        small_holes_vol = small_hole_count * math.pi * (small_hole_d / 2) ** 2 * H
        expected_vol = base_vol - center_hole_vol - small_holes_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected {expected_vol:.8f}, got {actual_vol:.8f} (rel err {rel_err:.4%})"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997300/gpt_generated.stl')
