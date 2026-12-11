import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (unitless; treat as consistent units) ---
        L = 1.5
        W = 0.40625
        H = 0.023438
    
        hole_d = 0.046875
        hole_r = hole_d / 2.0
    
        side_pad = 0.048699
        width_pad = 0.039062  # provided but "centered along width" implies y=0 for the single hole
        left_pad = 0.242188
        right_pad = 0.242228
    
        TOL = 1e-4
    
        # --- Step 1: Base rectangular plate (use box so it's centered about origin initially) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Base plate] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} | expected {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"[Step 1 - Base plate] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f} | expected ~{-H/2:.6f}, {H/2:.6f} (before translate)")
        print(f"[Step 1 - Base plate] Volume={s1.Volume():.9f} | expected {L*W*H:.9f}")
        print(f"[Step 1 - Base plate] Faces={result.faces().size()} | expected 6")
        print(f"[Step 1 - Base plate] "
              f"{'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL and abs(bb1.zmin+H/2)<TOL) else 'MISMATCH: base placement/dims'}")
    
        # --- Step 2: 3 through-holes in triangular pattern ---
        # Edges (plate centered at origin currently)
        x_min = -L / 2.0
        x_max = +L / 2.0
    
        # One hole near left end, centered along width (y=0). (width_pad not applied due to "centered along width")
        x_left_hole = x_min + left_pad
        y_left_hole = 0.0
    
        # Two holes near right end, symmetric about y=0 with side padding from the Y edges
        x_right_pair = x_max - right_pad
        y_right_offset = (W / 2.0) - side_pad
    
        hole_pts = [
            (x_left_hole, y_left_hole),
            (x_right_pair, +y_right_offset),
            (x_right_pair, -y_right_offset),
        ]
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)  # through-hole through the solid
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        expected_plate_vol = L * W * H
        expected_hole_vol = 3.0 * math.pi * (hole_r ** 2) * H
        expected_vol2 = expected_plate_vol - expected_hole_vol
        print("[Step 2 - Holes cut] Hole points (x,y): " + ", ".join([f"({p[0]:.6f},{p[1]:.6f})" for p in hole_pts]))
        print(f"[Step 2 - Holes cut] BoundingBox (x,y,z): {bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} | expected unchanged {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"[Step 2 - Holes cut] Volume={s2.Volume():.9f} | expected ~{expected_vol2:.9f} (plate - 3 holes)")
        print(f"[Step 2 - Holes cut] Cylindrical faces={cyl_faces} | expected 3")
        print(f"[Step 2 - Holes cut] "
              f"{'PASS' if (abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-H)<TOL and cyl_faces==3) else 'MISMATCH: bbox or hole faces'}")
    
        # --- Step 3: Translate up by half height so base sits on Z=0 ---
        result = result.translate((0, 0, H / 2.0))
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        print(f"[Step 3 - Translate] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f} | expected 0.000000, {H:.6f}")
        print(f"[Step 3 - Translate] BoundingBox (x,y,z): {bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f} | expected {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"[Step 3 - Translate] Cylindrical faces={result.faces('%Cylinder').size()} | expected 3")
        print(f"[Step 3 - Translate] "
              f"{'PASS' if (abs(bb3.zmin-0.0)<TOL and abs(bb3.zmax-H)<TOL) else 'MISMATCH: Z alignment'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Z alignment (base at Z=0)
        assert abs(bb.zmin - 0.0) < TOL, f"Base Z (zmin): expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Top Z (zmax): expected {H}, got {bb.zmax}"
    
        # Hole face count: 3 through-holes => 3 cylindrical faces
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final == 3, f"Cylindrical faces: expected 3, got {cyl_faces_final}"
    
        # Volume check
        expected_vol = expected_plate_vol - expected_hole_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.3%})"
    
        # Basic sanity: one solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00996473/gpt_generated.stl')
