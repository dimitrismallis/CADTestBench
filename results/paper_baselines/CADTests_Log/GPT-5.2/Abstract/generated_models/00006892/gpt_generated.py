import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 120.0   # length along X
        W = 30.0    # width along Y
        H = 20.0    # height along Z
        r = 8.0     # semicircle radius
    
        TOL = 1e-2
    
        # --- Step 1: Long rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base prism] BB (x,y,z)=({bb1.xlen:.2f},{bb1.ylen:.2f},{bb1.zlen:.2f}) expected=({L:.2f},{W:.2f},{H:.2f})")
        print(f"[Step 1 - Base prism] Volume={s1.Volume():.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Base prism] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base prism] {'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL) else 'MISMATCH'}")
    
        # --- Step 2: Semi-circle cut along the length (half-cylinder cut running along X) ---
        # Make the semicircle profile on the global YZ plane located at x = -L/2 (left face),
        # then cut in +X direction by length L.
        prof = (
            cq.Workplane("YZ", origin=(-L/2, 0, 0))
            .moveTo(-r, 0)
            .radiusArc((r, 0), r)  # upper semicircle in the local YZ plane coordinates
            .close()
        )
    
        # Cut the profile into the base solid
        result = result.cut(prof.extrude(L))  # extrude along +X by default on YZ plane
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        half_cyl_cut_vol = 0.5 * math.pi * (r ** 2) * L
        expected_vol2 = expected_vol1 - half_cyl_cut_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Semi-cylinder cut] BB (x,y,z)=({bb2.xlen:.2f},{bb2.ylen:.2f},{bb2.zlen:.2f}) expected unchanged=({L:.2f},{W:.2f},{H:.2f})")
        print(f"[Step 2 - Semi-cylinder cut] Volume={s2.Volume():.2f} expected≈{expected_vol2:.2f}")
        print(f"[Step 2 - Semi-cylinder cut] Cylindrical faces={cyl_faces} expected>=1")
        print(f"[Step 2 - Semi-cylinder cut] Total faces={result.faces().size()} (info)")
        ok_dims = (abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-H)<TOL)
        ok_vol = abs(s2.Volume() - expected_vol2) / expected_vol2 < 0.02
        print(f"[Step 2 - Semi-cylinder cut] {'PASS' if (ok_dims and ok_vol and cyl_faces>=1) else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall length (X) expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y) expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z) expected {H}, got {bb.zlen}"
    
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        expected_vol = expected_vol1 - half_cyl_cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume expected ≈{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        cyl_cnt = final.faces("%Cylinder").size()
        assert cyl_cnt >= 1, f"Expected at least 1 cylindrical face from semi-circle cut, got {cyl_cnt}"
    
        # Cut is uniform along X, so center of mass x remains ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass x expected ~0, got {com.x}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00006892/gpt_generated.stl')
