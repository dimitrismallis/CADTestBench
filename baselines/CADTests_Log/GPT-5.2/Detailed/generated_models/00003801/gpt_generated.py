import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        h = 0.09494
        od = 1.5
        orad = od / 2.0
    
        hole_d = 0.93038
        hole_r = hole_d / 2.0
    
        TOL = 1e-4
    
        # --- Step 1: Outer cylinder ---
        result = cq.Workplane("XY").cylinder(height=h, radius=orad)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        outer_vol_expected = math.pi * (orad**2) * h
        print("[Step 1 - Outer cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.5f}, {bb1.ylen:.5f}, {bb1.zlen:.5f}) expected approx ({od:.5f}, {od:.5f}, {h:.5f})")
        print(f"[Step 1 - Outer cylinder] Volume: {s1.Volume():.8f} expected {outer_vol_expected:.8f}")
        print(f"[Step 1 - Outer cylinder] Faces: {result.faces().size()} (expected 3 for a simple cylinder)")
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 1)")
        step1_ok = (abs(bb1.xlen - od) < 1e-3 and abs(bb1.ylen - od) < 1e-3 and abs(bb1.zlen - h) < 1e-3)
        print(f"[Step 1 - Outer cylinder] {'PASS' if step1_ok else 'MISMATCH: outer cylinder dimensions off'}")
    
        # --- Step 2: Central through-hole (same height as cylinder) ---
        # Use hole(depth=h) to guarantee same height cut (rather than cutThruAll), per request.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d, depth=h)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        inner_vol_expected = math.pi * (hole_r**2) * h
        tube_vol_expected = outer_vol_expected - inner_vol_expected
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Through hole] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.5f}, {bb2.ylen:.5f}, {bb2.zlen:.5f}) expected approx ({od:.5f}, {od:.5f}, {h:.5f})")
        print(f"[Step 2 - Through hole] Volume: {s2.Volume():.8f} expected {tube_vol_expected:.8f}")
        print(f"[Step 2 - Through hole] Faces: {result.faces().size()} (expected 4: 2 annular planes + 2 cylinders)")
        print(f"[Step 2 - Through hole] Cylindrical faces: {cyl_faces} (expected 2: outer wall + hole wall)")
        step2_ok = (
            abs(bb2.xlen - od) < 1e-3 and abs(bb2.ylen - od) < 1e-3 and abs(bb2.zlen - h) < 1e-3
            and cyl_faces >= 2
        )
        print(f"[Step 2 - Through hole] {'PASS' if step2_ok else 'MISMATCH: hole cut may be wrong'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        assert abs(bb.xlen - od) < 1e-3, f"Overall X length: expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < 1e-3, f"Overall Y length: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - h) < 1e-4, f"Overall Z length (height): expected {h}, got {bb.zlen}"
    
        # Center should remain at origin for a centered cylinder with concentric hole
        c = final.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, f"Center: expected near (0,0,0), got {c}"
    
        # Volume check (outer minus inner)
        outer_vol = math.pi * (orad**2) * h
        inner_vol = math.pi * (hole_r**2) * h
        expected_vol = outer_vol - inner_vol
        actual_vol = final.Volume()
        # Allow a small relative tolerance due to kernel numeric effects on small height
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel_err={rel_err})"
    
        # Face-type checks
        cyl_count = result.faces("%Cylinder").size()
        plane_count = result.faces("%Plane").size()
        assert cyl_count >= 2, f"Cylindrical faces: expected at least 2 (outer+inner), got {cyl_count}"
        assert plane_count >= 2, f"Planar faces: expected at least 2 (top+bottom annular), got {plane_count}"
    
        # Sanity: one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00003801/gpt_generated.stl')
