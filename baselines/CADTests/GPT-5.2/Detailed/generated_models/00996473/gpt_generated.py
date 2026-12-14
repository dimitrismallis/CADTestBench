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
        # --- Parameters (units as provided) ---
        L = 1.5
        W = 0.40625
        H = 0.023438
    
        hole_d = 0.046875
        hole_r = hole_d / 2.0
    
        side_padding = 0.048699
        width_padding = 0.039062
        left_padding = 0.242188
        right_padding = 0.242228
    
        # --- Step 1: Base rectangular prism (centered on XY, centered in Z initially) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Hole center calculations (in the same centered coordinate system as the box) ---
        # Box spans: x in [-L/2, +L/2], y in [-W/2, +W/2]
        x_left_end = -L / 2.0
        x_right_end = L / 2.0
    
        # Hole A: centered along width, near left end
        holeA = (x_left_end + left_padding, 0.0)
    
        # Holes B/C: near right end, symmetric about y=0, inset from +/-W/2 by width_padding
        x_bc = x_right_end - right_padding
        y_bc = (W / 2.0) - width_padding
        holeB = (x_bc, +y_bc)
        holeC = (x_bc, -y_bc)
    
        hole_pts = [holeA, holeB, holeC]
    
        # --- Step 3: Cut the three through holes from the top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Step 4: Translate so the bottom face is at Z=0 (move up by H/2) ---
        result = result.translate((0, 0, H / 2.0))
    
        # --- Final object verification ---
        TOL = 1e-3
        INSIDE_TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: now expected zmin=0, zmax=H
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at Z=0: expected zmin 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Top at Z=H: expected zmax {H}, got {bb.zmax}"
    
        # Sanity: padding values are plausible
        assert 0 <= left_padding <= L, f"Left padding sanity: expected in [0, {L}], got {left_padding}"
        assert 0 <= right_padding <= L, f"Right padding sanity: expected in [0, {L}], got {right_padding}"
        assert 0 <= width_padding <= (W / 2.0), f"Width padding sanity: expected in [0, {W/2.0}], got {width_padding}"
        assert 0 <= side_padding < (W / 2.0), f"Side padding sanity: expected in [0, {W/2.0}), got {side_padding}"
    
        # Cylindrical faces: each through-hole contributes one cylindrical face
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (one per hole), got {cyl_faces}"
    
        # Volume check (base box minus 3 cylindrical through-holes)
        expected_vol = (L * W * H) - 3.0 * (math.pi * (hole_r ** 2) * H)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_vol:.8f}, got {actual_vol:.8f} (rel err {rel_err:.4f})"
        )
    
        # Hole location & existence checks using isInside sampling
        # - Center of each hole at mid-height must be outside material (void)
        # - A point slightly beyond the radius in +X/+Y direction should be inside material (solid)
        z_mid = H / 2.0
        eps_out = 0.002  # small margin beyond the radius
        for i, (x, y) in enumerate(hole_pts):
            center_inside = solid.isInside((x, y, z_mid), tolerance=INSIDE_TOL)
            assert center_inside is False, (
                f"Hole {i} center void: expected point {(x, y, z_mid)} to be outside material, got isInside={center_inside}"
            )
    
            # pick two radial directions to avoid accidentally sampling along any pathological edge
            p1 = (x + hole_r + eps_out, y, z_mid)
            p2 = (x, y + hole_r + eps_out, z_mid)
    
            p1_inside = solid.isInside(p1, tolerance=INSIDE_TOL)
            p2_inside = solid.isInside(p2, tolerance=INSIDE_TOL)
            assert p1_inside is True, (
                f"Hole {i} surrounding material (X+): expected point {p1} inside material, got isInside={p1_inside}"
            )
            assert p2_inside is True, (
                f"Hole {i} surrounding material (Y+): expected point {p2} inside material, got isInside={p2_inside}"
            )
    
        # Check that a point away from holes is inside the solid material
        probe = (0.0, 0.0, z_mid)
        assert solid.isInside(probe, tolerance=INSIDE_TOL) is True, (
            f"Material probe: expected point {probe} to be inside material, got outside"
        )
    
        # Confirm holeB/holeC symmetry about Y=0 and that holeA is on centerline
        assert abs(holeB[1] + holeC[1]) < TOL, f"Hole B/C symmetry: expected yB=-yC, got yB={holeB[1]}, yC={holeC[1]}"
        assert abs(holeA[1]) < TOL, f"Hole A centerline: expected y=0, got y={holeA[1]}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00996473/gpt_generated.stl')
