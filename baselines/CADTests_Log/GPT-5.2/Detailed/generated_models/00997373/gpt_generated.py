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
        # Parameters (units as given)
        L = 1.5
        W = 0.016304
        H = 1.22283
    
        hole_d = 0.130435
        hole_r = hole_d / 2.0
    
        spacing = 0.195652
        first_from_left = 0.433378
    
        # --- Step 1: Base box ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        base_vol = result.val().Volume()
        print(f"[Step 1 - Base box] BoundingBox (xlen,ylen,zlen)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 1 - Base box] Volume={base_vol:.9f} expected={L*W*H:.9f}")
        print(f"[Step 1 - Base box] Faces={result.faces().size()} expected=6")
        ok_dims = (abs(bb.xlen - L) < 1e-6 and abs(bb.ylen - W) < 1e-6 and abs(bb.zlen - H) < 1e-6)
        print(f"[Step 1 - Base box] {'PASS' if ok_dims else 'MISMATCH: base dimensions incorrect'}")
    
        # Hole X positions from left edge (xmin)
        xmin = bb.xmin
        x1 = xmin + first_from_left
        x2 = x1 + spacing
        x3 = x2 + spacing
        x_positions = [x1, x2, x3]
        z_center = 0.0  # centered box => mid-height
    
        print(f"[Step 1 - Base box] Computed hole X centers: {x_positions} (xmin={xmin:.6f})")
        print(f"[Step 1 - Base box] Hole spacing target: {spacing:.6f}, first-from-left target: {first_from_left:.6f}")
    
        # --- Step 2: Cut 3 holes through width (along Y axis) ---
        pts_xz = [(x, z_center) for x in x_positions]
        result = (
            result
            .faces(">Y")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pts_xz)
            .circle(hole_r)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Holes cut] BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.6f},{bb2.ylen:.6f},{bb2.zlen:.6f}) expected unchanged=({L:.6f},{W:.6f},{H:.6f})")
        print(f"[Step 2 - Holes cut] Volume={vol2:.9f} (base was {base_vol:.9f})")
        print(f"[Step 2 - Holes cut] Cylindrical faces count={cyl_faces} expected=3")
        ok_bb_unchanged = (abs(bb2.xlen - L) < 1e-6 and abs(bb2.ylen - W) < 1e-6 and abs(bb2.zlen - H) < 1e-6)
        print(f"[Step 2 - Holes cut] {'PASS' if ok_bb_unchanged else 'MISMATCH: overall dimensions changed after cutting'}")
    
        # --- Step 3: Non-fatal intersection probing (debug only; OCCT can be finicky on thin parts) ---
        solid = result.val()
        probe_eps_z = min(1e-3, H * 1e-4)
        line_tol = 1e-3
        for i, x in enumerate(x_positions, start=1):
            counts = []
            for z in (0.0, probe_eps_z, -probe_eps_z):
                faces_hit = solid.facesIntersectedByLine((x, 0.0, z), (0, 1, 0), tol=line_tol)
                counts.append(len(faces_hit))
            print(f"[Step 3 - Line check (debug)] Hole {i} at x={x:.6f}: hit counts at z=[0,±eps]={counts} (informational only)")
    
        # --- Debug: Step 3 ---
        print(f"[Step 3 - Totals] Total faces={result.faces().size()} total edges={result.edges().size()}")
    
        # --- Final object verification ---
        TOL = 5e-6
        bbF = result.val().BoundingBox()
    
        assert abs(bbF.xlen - L) < TOL, f"Overall length X: expected {L}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bbF.ylen}"
        assert abs(bbF.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bbF.zlen}"
    
        # Hole presence check: cylindrical faces
        cylF = result.faces("%Cylinder").size()
        assert cylF == 3, f"Cylindrical faces: expected 3 (one per hole), got {cylF}"
    
        # Verify the intended X placement math (derived from bbox xmin)
        xminF = bbF.xmin
        exp_xs = [xminF + first_from_left,
                  xminF + first_from_left + spacing,
                  xminF + first_from_left + 2 * spacing]
        for i in range(3):
            assert abs(x_positions[i] - exp_xs[i]) < 1e-9, (
                f"Hole {i+1} X center mismatch: expected {exp_xs[i]}, got {x_positions[i]}"
            )
    
        # Volume check: base minus 3 cylinders with height=W (since holes cut through width)
        base_vol_expected = L * W * H
        hole_vol_expected = 3.0 * math.pi * (hole_r ** 2) * W
        expected_vol = base_vol_expected - hole_vol_expected
        actual_vol = result.val().Volume()
    
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.10, (
            f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.3f})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997373/gpt_generated.stl')
