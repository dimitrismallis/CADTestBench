import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given in prompt)
        L = 1.5
        W = 0.004152
        H = 0.720946
        R_req = 0.077855
    
        # Tolerances
        TOL = 1e-4
        EPS = 1e-6
    
        # --- Step 0: Determine feasible fillet radius ---
        # For any edge on this thin plate, adjacent faces include the width W,
        # so radius must be <= W/2 to avoid self-intersection / kernel failure.
        R_max = max(0.0, W / 2.0 - EPS)
        R = min(R_req, R_max)
    
        print(f"[Step 0 - Params] L={L:.6f}, W={W:.6f}, H={H:.6f}")
        print(f"[Step 0 - Params] Requested fillet R_req={R_req:.6f}")
        print(f"[Step 0 - Params] Computed R_max≈(W/2 - eps)={R_max:.6f}")
        print(f"[Step 0 - Params] Applied fillet R={R:.6f} {'(CAPPED)' if R < R_req else '(AS REQUESTED)'}")
        print(f"[Step 0 - Params] {'PASS' if R > 0 else 'MISMATCH: non-positive fillet radius after capping'}")
    
        # --- Step 1: Create base rectangular prism (sharp edges) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = L * W * H
        print(f"[Step 1 - Box] BoundingBox (x,y,z)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Box] Volume={vol1:.9f} expected={exp_vol1:.9f}")
        print(f"[Step 1 - Box] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Box] Edges={result.edges().size()} expected=12")
        print(f"[Step 1 - Box] {'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL) else 'MISMATCH: box dimensions'}")
    
        # --- Step 2: Fillet edges along length direction (edges parallel to X) ---
        # Apply to all edges parallel to X. With the capped radius, OCCT should succeed.
        result = result.edges("|X").fillet(R)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        print(f"[Step 2 - Fillet |X] Applied fillet radius R={R:.6f} (requested {R_req:.6f})")
        print(f"[Step 2 - Fillet |X] BoundingBox (x,y,z)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected approx=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 2 - Fillet |X] Volume={vol2:.9f} (should be < {vol1:.9f})")
        print(f"[Step 2 - Fillet |X] Faces={total_faces} (should be > 6)")
        print(f"[Step 2 - Fillet |X] Cylindrical faces={cyl_faces} (should be > 0)")
        print(f"[Step 2 - Fillet |X] {'PASS' if (abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-H)<TOL and vol2 < vol1 and cyl_faces > 0) else 'MISMATCH: fillet results unexpected'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions should remain the same for edge fillets on a box
        assert abs(bb.xlen - L) < TOL, f"Overall length (X) expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y) expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z) expected {H}, got {bb.zlen}"
    
        # Must be a single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Filleting should create cylindrical faces
        cyl = result.faces("%Cylinder").size()
        assert cyl > 0, f"Expected >0 cylindrical faces after fillet, got {cyl}"
    
        # Volume should reduce relative to sharp-edged box
        sharp_vol = L * W * H
        final_vol = final.Volume()
        assert final_vol < sharp_vol, f"Expected volume < sharp box volume ({sharp_vol}), got {final_vol}"
    
        # Verify we respected feasibility (capping if necessary)
        assert R <= W/2.0 + 1e-9, f"Applied fillet radius must be <= W/2; got R={R}, W/2={W/2.0}"
        assert abs(R - min(R_req, R_max)) < 1e-9, f"Applied radius mismatch: expected {min(R_req, R_max)}, got {R}"
    
        # Center should remain near origin due to symmetry
        c = final.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, (
            f"Expected center near (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681463/gpt_generated.stl')
