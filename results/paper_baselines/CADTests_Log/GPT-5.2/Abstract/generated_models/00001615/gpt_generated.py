import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        D = 40.0          # cylinder diameter
        R = D / 2.0
        H = 60.0          # cylinder height
    
        # Cut portion: approx 1/4 of height and 1/4 diameter
        cut_h = H * 0.25
        cut_w = D * 0.25  # X extent of cut block
        cut_d = D * 0.25  # Y extent of cut block
    
        # Place cut block near +X,+Y so it bites into the rim.
        # With R=20, cut_w=cut_d=10 => center at (15,15) gives footprint x,y in [10,20]
        x0 = R - cut_w / 2.0
        y0 = R - cut_d / 2.0
    
        TOL = 1e-2
    
        # --- Step 1: Create base cylinder (axis along Z) ---
        result = cq.Workplane("XY").cylinder(H, R)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (R**2) * H
        print(f"[Step 1 - Base cylinder] BB (x,y,z)=({bb1.xlen:.2f},{bb1.ylen:.2f},{bb1.zlen:.2f}) expected=({D:.2f},{D:.2f},{H:.2f})")
        print(f"[Step 1 - Base cylinder] Volume={s1.Volume():.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Base cylinder] Faces={result.faces().size()} (typical cylinder: 3)")
        print(f"[Step 1 - Base cylinder] Cylindrical faces={result.faces('%Cylinder').size()} expected=1")
        print(f"[Step 1 - Base cylinder] {'PASS' if abs(bb1.xlen-D)<TOL and abs(bb1.ylen-D)<TOL and abs(bb1.zlen-H)<TOL else 'MISMATCH: cylinder dimensions'}")
    
        # --- Step 2: Cut a notch from the top (approx 1/4 height and 1/4 diameter) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(x0, y0)
            .rect(cut_w, cut_d)
            .cutBlind(-cut_h)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        print(f"[Step 2 - Top notch cut] BB (x,y,z)=({bb2.xlen:.2f},{bb2.ylen:.2f},{bb2.zlen:.2f}) expected unchanged=({D:.2f},{D:.2f},{H:.2f})")
        print(f"[Step 2 - Top notch cut] Volume={s2.Volume():.2f} (should be < base {expected_vol1:.2f})")
        print(f"[Step 2 - Top notch cut] Faces={result.faces().size()} (should be > 3 after notch)")
        print(f"[Step 2 - Top notch cut] Planar faces={result.faces('%Plane').size()} (should increase vs base)")
        print(f"[Step 2 - Top notch cut] {'PASS' if abs(bb2.xlen-D)<TOL and abs(bb2.ylen-D)<TOL and abs(bb2.zlen-H)<TOL and s2.Volume() < expected_vol1 else 'MISMATCH: BB changed or volume not reduced'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size should remain that of the original cylinder (we only removed material)
        assert abs(bb.xlen - D) < TOL, f"Overall X size: expected {D}, got {bb.xlen}"
        assert abs(bb.ylen - D) < TOL, f"Overall Y size: expected {D}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z size: expected {H}, got {bb.zlen}"
    
        # Should still have exactly one cylindrical outer face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer wall), got {cyl_faces}"
    
        # Volume check: expected removed volume = intersection of original cylinder and cut block
        cyl_solid = cq.Workplane("XY").cylinder(H, R).val()
        cut_block = (
            cq.Workplane("XY")
            .workplane(offset=H/2.0)          # at top (since cylinder is centered on Z=0)
            .center(x0, y0)
            .box(cut_w, cut_d, cut_h, centered=(True, True, False))
            .translate((0, 0, -cut_h))        # extend down from top
            .val()
        )
        removed = cyl_solid.intersect(cut_block)
        removed_vol = removed.Volume()
        expected_final_vol = cyl_solid.Volume() - removed_vol
        actual_final_vol = solid.Volume()
    
        rel_err = abs(actual_final_vol - expected_final_vol) / expected_final_vol if expected_final_vol > 0 else 0.0
        assert rel_err < 0.02, (
            f"Volume mismatch: expected ~{expected_final_vol:.2f} (cyl - intersection), "
            f"got {actual_final_vol:.2f}, rel_err={rel_err:.4f}"
        )
    
        # Notch location/depth checks:
        # Pick an XY point that is inside BOTH:
        # - cylinder radius (sqrt(x^2+y^2) < R)
        # - notch footprint: x in [x0-cut_w/2, x0+cut_w/2], y in [y0-cut_d/2, y0+cut_d/2]
        # With current params: notch spans x,y in [10,20], choose (14,14) (inside cylinder: sqrt(392)=19.8)
        test_xy = (14.0, 14.0)
    
        test_pt_removed = (test_xy[0], test_xy[1], (H/2.0) - cut_h * 0.5)
        assert not solid.isInside(test_pt_removed, tolerance=1e-6), (
            f"Notch check failed: point {test_pt_removed} should be removed (outside), but isInside=True"
        )
    
        test_pt_kept = (test_xy[0], test_xy[1], -(H/2.0) + cut_h * 0.1)
        assert solid.isInside(test_pt_kept, tolerance=1e-6), (
            f"Notch depth check failed: point {test_pt_kept} should remain (inside), but isInside=False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00001615/gpt_generated.stl')
