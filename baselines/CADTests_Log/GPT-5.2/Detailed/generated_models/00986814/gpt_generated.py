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
        # Units are treated as mm by CadQuery; we will use the provided "units" directly.
        L = 0.25   # length along X
        W = 0.75   # width along Y
        H = 0.02   # base height along Z
    
        cyl_d = 0.07
        cyl_r = cyl_d / 2.0
        cyl_h = 0.04
    
        # Place the cylinders on one end of the rectangle (+Y end), next to each other along X.
        # Keep them fully on the top face with a small margin from the +Y edge.
        y_margin = 0.05
        y_cyl = (W / 2.0) - y_margin
    
        # Two cylinders next to each other: set center-to-center spacing a bit larger than diameter.
        spacing = 0.075
        x1 = -spacing / 2.0
        x2 = +spacing / 2.0
    
        # --- Step 1: Sketch rectangle and extrude to base height ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        exp_vol1 = L * W * H
        print(f"[Step 1 - Base plate] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f} (expected {L:.5f}, {W:.5f}, {H:.5f})")
        print(f"[Step 1 - Base plate] Volume: {vol1:.8f} (expected {exp_vol1:.8f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base plate] {'PASS' if (abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-H)<1e-6) else 'MISMATCH: base dimensions off'}")
    
        # --- Step 2: Add two cylinders on the top face at +Y end, next to each other ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x1, y_cyl), (x2, y_cyl)])
            .circle(cyl_r)
            .extrude(cyl_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_vol = 2.0 * math.pi * (cyl_r**2) * cyl_h
        exp_vol2 = exp_vol1 + cyl_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Cylinders] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f} (expected z ~ {H+cyl_h:.5f})")
        print(f"[Step 2 - Cylinders] Volume: {vol2:.8f} (expected ~{exp_vol2:.8f})")
        print(f"[Step 2 - Cylinders] Cylindrical faces: {cyl_faces} (expected at least 2)")
        print(f"[Step 2 - Cylinders] Faces total: {result.faces().size()} (info)")
        print(f"[Step 2 - Cylinders] {'PASS' if abs(bb2.zlen-(H+cyl_h))<1e-6 else 'MISMATCH: total height off'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        assert abs(bb.xlen - L) < 5e-4, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 5e-4, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < 5e-4, f"Overall Z height: expected {H+cyl_h}, got {bb.zlen}"
    
        # Volume: allow a bit of tolerance for kernel numeric effects.
        expected_vol = exp_vol1 + cyl_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume mismatch: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.3%})"
    
        # Ensure we actually created cylindrical side faces for the two cylinders
        # (each cylinder typically contributes 1 cylindrical face, so expect >=2).
        n_cyl_faces = result.faces("%Cylinder").size()
        assert n_cyl_faces >= 2, f"Expected at least 2 cylindrical faces for 2 cylinders, got {n_cyl_faces}"
    
        # Sanity: base top and bottom planar faces should exist
        assert result.faces(">Z").size() >= 1, f"Expected at least one top face at >Z, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() >= 1, f"Expected at least one bottom face at <Z, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00986814/gpt_generated.stl')
