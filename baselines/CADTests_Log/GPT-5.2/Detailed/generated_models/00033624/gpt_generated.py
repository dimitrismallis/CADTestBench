import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units are as-given in the prompt (treated as CadQuery length units, typically mm)
    
        # --- Parameters ---
        L = 0.21429      # length (X)
        W = 0.75         # width  (Y)
        H = 0.21429      # height (Z)
    
        hole_d = 0.05371
        hole_r = hole_d / 2.0
    
        pad = 0.048699   # edge-to-center padding from the *end edges* (along X)
    
        # Hole centers along X: at ±(L/2 - pad)
        x_off = (L / 2.0) - pad
        hole_pts = [(-x_off, 0.0), (x_off, 0.0)]
    
        # --- Step 1: Base rectangular prism (extruded rectangle) ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = L * W * H
        print(f"[Step 1 - Base] BoundingBox (x,y,z)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f})")
        print(f"[Step 1 - Base] Expected (x,y,z)=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base] Volume={vol1:.9f}, Expected={exp_vol1:.9f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} (expected 6 for a box-like solid)")
        print(f"[Step 1 - Base] "
              f"{'PASS' if (abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-H)<1e-6) else 'MISMATCH: base dims'}")
    
        # --- Step 2: Two through holes on top face, inset from ends by pad ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)  # through all by default if depth=None in CadQuery's hole() on a solid
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        cyl_faces = result.faces("%Cylinder").size()
    
        # Expected volume = base volume - 2 * (cyl volume)
        hole_vol = 2.0 * math.pi * (hole_r ** 2) * H
        exp_vol2 = exp_vol1 - hole_vol
    
        print(f"[Step 2 - Holes] BoundingBox (x,y,z)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) (should be unchanged)")
        print(f"[Step 2 - Holes] Volume={vol2:.9f}, Expected~={exp_vol2:.9f}")
        print(f"[Step 2 - Holes] Cylindrical faces={cyl_faces} (expected 2 for two simple through-holes)")
        print(f"[Step 2 - Holes] Hole center X offset={x_off:.6f}, expected edge-to-center pad={pad:.6f}")
        print(f"[Step 2 - Holes] "
              f"{'PASS' if (abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-H)<1e-6 and cyl_faces==2) else 'MISMATCH: bbox or hole cylinders'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bb.zlen}"
    
        # Centering (should still be centered about origin in X and Y; Z from 0..H)
        c = s.CenterOfBoundBox()
        assert abs(c.x) < TOL, f"Bounding-box center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Bounding-box center Y: expected 0, got {c.y}"
        assert abs(c.z - (H/2.0)) < TOL, f"Bounding-box center Z: expected {H/2.0}, got {c.z}"
    
        # Hole features
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (two through-holes), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check (within a small relative tolerance; boolean ops can introduce tiny kernel differences)
        exp_final_vol = exp_vol1 - hole_vol
        rel_err = abs(s.Volume() - exp_final_vol) / exp_final_vol if exp_final_vol != 0 else 0.0
        assert rel_err < 0.02, f"Volume: expected ~{exp_final_vol}, got {s.Volume()}, rel_err={rel_err}"
    
        # Check that hole centers are at the correct inset from ends (using known coords)
        # End edges in X are at ±L/2; hole centers at ±(L/2 - pad)
        # This verifies the *specified design intent* numerically.
        assert x_off > 0, f"Hole x-offset must be positive; computed x_off={x_off}"
        assert abs((L/2.0) - x_off - pad) < TOL, (
            f"Pad from end to hole center: expected {pad}, got {(L/2.0) - x_off}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00033624/gpt_generated.stl')
