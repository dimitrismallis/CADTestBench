import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        L = 0.75
        W = 0.5
        H = 0.375
    
        d_sc = 0.5357
        r_sc = d_sc / 2.0
    
        TOL = 1e-3
    
        # --- Step 1: Base block ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        print(f"[Step 1 - Base block] BB (x,y,z)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base block] Volume={vol1:.9f} expected={L*W*H:.9f}")
        print(f"[Step 1 - Base block] Faces={result.faces().size()} expected=6")
        ok1 = (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL)
        print(f"[Step 1 - Base block] {'PASS' if ok1 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Side-face semicircle cutout (positioned to fit within height) ---
        # Workplane on +X face: local X->global Y, local Y->global Z.
        # To keep semicircle fully within the face height, place its arc downward and shift it up:
        # Put arc "down" (toward -localY). Topmost point then is at y0 + 0, bottom at y0 - r.
        # Ensure bottom >= -H/2 => y0 - r >= -H/2 => y0 >= r - H/2.
        # Choose y0 = r - H/2, so the bottom just touches the -Z face.
        # Diameter line at localY=y0 lies within face.
        y0 = r_sc - H / 2.0
    
        cut_depth = L
        result = (
            result
            .faces(">X").workplane(centerOption="CenterOfMass")
            .moveTo(-r_sc, y0)                      # left end of diameter
            .threePointArc((0, y0 - r_sc), (r_sc, y0))  # arc bulges downward
            .lineTo(-r_sc, y0)
            .close()
            .cutBlind(-cut_depth)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        cyl_faces2 = result.faces("%Cylinder").size()
        solids_ct2 = result.solids().size()
        print(f"[Step 2 - Semicircle cut] y0={y0:.6f} (chosen to fit within height H)")
        print(f"[Step 2 - Semicircle cut] BB (x,y,z)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 2 - Semicircle cut] Volume={vol2:.9f} (should be < {vol1:.9f}) delta={vol1-vol2:.9f}")
        print(f"[Step 2 - Semicircle cut] Cylindrical faces={cyl_faces2} (expected >=1)")
        print(f"[Step 2 - Semicircle cut] Solids count={solids_ct2} (expected 1)")
        ok2 = (abs(bb2.zlen - H) < TOL and abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and vol2 < vol1 and solids_ct2 == 1)
        print(f"[Step 2 - Semicircle cut] {'PASS' if ok2 else 'MISMATCH: dims/volume/solids-count unexpected'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bb.zlen}"
    
        cyl = result.faces("%Cylinder").size()
        assert cyl >= 1, f"Cylindrical faces: expected >=1 due to curved cut surface, got {cyl}"
    
        base_vol = L * W * H
        removed = base_vol - vol
        assert removed > 0, f"Removed volume: expected > 0, got {removed}"
        assert 0 < vol < base_vol, f"Final volume: expected between 0 and {base_vol}, got {vol}"
    
        # Check cut opens on +X face: point near +X face, at local coordinates around the cut region should be outside.
        # Use a point at mid-Y, and at Z corresponding to y0 (since localY->globalZ)
        test_pt = (bb.xmax - 1e-4, 0.0, y0)  # global Y=0, global Z=y0
        inside = final_solid.isInside(test_pt, tolerance=1e-6)
        assert inside is False, f"Cut opening check: expected point {test_pt} outside solid (in cutout), isInside()={inside}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00995759/gpt_generated.stl')
