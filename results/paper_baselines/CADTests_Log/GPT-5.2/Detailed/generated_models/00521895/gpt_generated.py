import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        L = 1.0
        W = 0.75
        H = 0.75
    
        cyl_od = 0.5
        cyl_or = cyl_od / 2.0
    
        wall = 0.05
        cyl_ir = max(cyl_or - wall, 0.01)
    
        TOL = 1e-3
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=(True, True, True))
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        exp_vol1 = L * W * H
        print(f"[Step 1 - Base prism] BoundingBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f} (expected {L:.4f}, {W:.4f}, {H:.4f})")
        print(f"[Step 1 - Base prism] Volume: {vol1:.6f} (expected {exp_vol1:.6f})")
        print(f"[Step 1 - Base prism] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base prism] PASS/MISMATCH: {'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-H)<TOL and abs(vol1-exp_vol1)<1e-9) else 'MISMATCH'}")
    
        # --- Step 2: Cut outer cylinder through all (create big through-hole) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(cyl_od)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        exp_vol2 = exp_vol1 - (math.pi * cyl_or**2 * H)
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Outer hole] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f} (expected {L:.4f}, {W:.4f}, {H:.4f})")
        print(f"[Step 2 - Outer hole] Volume: {vol2:.6f} (expected ~{exp_vol2:.6f})")
        print(f"[Step 2 - Outer hole] Cylindrical faces: {cyl_faces2} (expected >=1)")
        print(f"[Step 2 - Outer hole] PASS/MISMATCH: {'PASS' if (abs(vol2-exp_vol2)/exp_vol2 < 5e-3 and cyl_faces2>=1) else 'MISMATCH'}")
    
        # --- Step 3: Add back inner cylinder as solid (leaves annular void) ---
        inner_cyl = cq.Workplane("XY").circle(cyl_ir).extrude(H, combine=False).translate((0, 0, -H/2))
        result = result.union(inner_cyl.val())
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        annulus_cut_vol = math.pi * (cyl_or**2 - cyl_ir**2) * H
        exp_vol3 = exp_vol1 - annulus_cut_vol
        cyl_faces3 = result.faces("%Cylinder").size()
        print(f"[Step 3 - Annular void] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f} (expected {L:.4f}, {W:.4f}, {H:.4f})")
        print(f"[Step 3 - Annular void] Volume: {vol3:.6f} (expected ~{exp_vol3:.6f})")
        print(f"[Step 3 - Annular void] Cylindrical faces: {cyl_faces3} (expected 2: annulus inner+outer walls)")
        print(f"[Step 3 - Annular void] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 3 - Annular void] PASS/MISMATCH: {'PASS' if (abs(vol3-exp_vol3)/exp_vol3 < 5e-3 and cyl_faces3==2 and result.solids().size()==1) else 'MISMATCH'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert abs(bb.xlen - L) < TOL, f"Overall length (X) expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y) expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z) expected {H}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Expected 2 cylindrical faces from annular void (inner+outer), got {cyl_faces}"
    
        exp_total = exp_vol1 - annulus_cut_vol
        rel_err = abs(vol - exp_total) / exp_total
        assert rel_err < 0.01, f"Volume expected ~{exp_total}, got {vol} (rel err {rel_err:.4%})"
    
        # Point inside the annular void should be outside solid
        test_r = (cyl_ir + cyl_or) / 2.0
        inside = result.val().isInside((test_r, 0, 0), tolerance=1e-6)
        assert inside is False, f"Expected point in annular void to be outside material, but isInside returned {inside}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00521895/gpt_generated.stl')
