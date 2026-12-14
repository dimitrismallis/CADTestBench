import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units as given in prompt (treat as mm-equivalent units)
        L = 1.5
        W = 1.5
        H = 0.09375
    
        tri_bottom_leg = 1.125   # along bottom edge from bottom-right towards left
        tri_right_leg  = 1.3125  # along right edge from bottom-right towards up
    
        TOL = 1e-7
    
        # --- Step 1: Base square extruded to height (centered in Z) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base] BB (x,y,z)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base] Volume={s1.Volume():.9f} expected={expected_vol1:.9f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base] {'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL) else 'MISMATCH: dimensions'}")
    
        # --- Step 2: Create cutting solid (triangular prism) aligned to bottom-right corner ---
        x_br = L / 2.0     # +0.75
        y_br = -W / 2.0    # -0.75
    
        A = (x_br, y_br)
        B = (x_br - tri_bottom_leg, y_br)
        C = (x_br, y_br + tri_right_leg)
    
        # Extrude triangle as a prism in +Z from z=0..H, then translate to center at z=0 (i.e., -H/2..+H/2)
        cutter = (
            cq.Workplane("XY")
            .moveTo(A[0], A[1]).lineTo(B[0], B[1]).lineTo(C[0], C[1]).close()
            .extrude(H)
            .translate((0, 0, -H/2.0))
        )
    
        # --- Debug: Step 2 ---
        cut_solid = cutter.val()
        bb_cut = cut_solid.BoundingBox()
        tri_area = 0.5 * tri_bottom_leg * tri_right_leg
        expected_cut_vol = tri_area * H
        print(f"[Step 2 - Cutter prism] Triangle pts A{A}, B{B}, C{C}")
        print(f"[Step 2 - Cutter prism] BB (x,y,z)=({bb_cut.xlen:.6f}, {bb_cut.ylen:.6f}, {bb_cut.zlen:.6f}) expected z={H:.6f}")
        print(f"[Step 2 - Cutter prism] zmin={bb_cut.zmin:.6f}, zmax={bb_cut.zmax:.6f} expected=({-H/2.0:.6f}, {H/2.0:.6f})")
        print(f"[Step 2 - Cutter prism] Volume={cut_solid.Volume():.9f} expected={expected_cut_vol:.9f}")
        ok_cut_vol = abs(cut_solid.Volume() - expected_cut_vol) / expected_cut_vol < 1e-6
        ok_cut_z = (abs(bb_cut.zlen - H) < TOL and abs(bb_cut.zmin + H/2.0) < 1e-6 and abs(bb_cut.zmax - H/2.0) < 1e-6)
        print(f"[Step 2 - Cutter prism] {'PASS' if (ok_cut_vol and ok_cut_z) else 'MISMATCH: cutter volume/z'}")
    
        # --- Step 3: Subtract cutter from base ---
        result = result.cut(cutter)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        expected_vol3 = expected_vol1 - expected_cut_vol
        print(f"[Step 3 - After cut] BB (x,y,z)=({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected unchanged=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 3 - After cut] Volume={s3.Volume():.9f} expected={expected_vol3:.9f}")
        print(f"[Step 3 - After cut] Faces={result.faces().size()} (informational)")
        print(f"[Step 3 - After cut] CylindricalFaces={result.faces('%Cylinder').size()} expected=0")
        ok_bb3 = (abs(bb3.xlen-L) < TOL and abs(bb3.ylen-W) < TOL and abs(bb3.zlen-H) < TOL)
        ok_vol3 = abs(s3.Volume() - expected_vol3) / expected_vol3 < 1e-6
        print(f"[Step 3 - After cut] {'PASS' if (ok_bb3 and ok_vol3) else 'MISMATCH: bb/vol'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
    
        expected_vol = (L * W - tri_area) * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Containment checks (avoid exact boundary)
        z_mid = 0.0
        p_removed = (x_br - 0.001, y_br + 0.001, z_mid)  # should be cut away
        p_kept = (-L/2 + 0.001, -W/2 + 0.001, z_mid)     # should remain
    
        assert solid.isInside(p_removed, tolerance=1e-6) is False, f"Removed-corner containment: expected outside at {p_removed}"
        assert solid.isInside(p_kept, tolerance=1e-6) is True, f"Kept-corner containment: expected inside at {p_kept}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00673788/gpt_generated.stl')
