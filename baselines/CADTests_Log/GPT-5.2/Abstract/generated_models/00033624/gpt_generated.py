import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 120.0   # overall length (X)
        W = 30.0    # overall width (Y)
        T = 10.0    # thickness (Z)
    
        hole_d = 8.0
        end_margin = 15.0  # hole center distance from each end along X
        hole_y = 0.0       # centered in Y
    
        TOL = 1e-2
    
        # --- Step 1: Long rectangle extruded (a box) ---
        result = cq.Workplane("XY").box(L, W, T)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * T
        print(f"[Step 1 - Base solid] BoundingBox (x,y,z)=({bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f}) expected=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base solid] Volume={vol:.2f} expected={expected_vol:.2f}")
        print(f"[Step 1 - Base solid] Faces={result.faces().size()} expected=6")
        ok_dims = (abs(bb.xlen - L) < TOL) and (abs(bb.ylen - W) < TOL) and (abs(bb.zlen - T) < TOL)
        ok_vol = abs(vol - expected_vol) / expected_vol < 1e-6
        print(f"[Step 1 - Base solid] {'PASS' if (ok_dims and ok_vol and result.faces().size()==6) else 'MISMATCH: base solid not as expected'}")
    
        # --- Step 2: Two through-holes near ends ---
        hole_pts = [(-L/2 + end_margin, hole_y), (L/2 - end_margin, hole_y)]
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)  # through-hole by default for a solid when depth=None
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        hole_vol = 2.0 * math.pi * (hole_d/2.0)**2 * T
        expected_vol2 = expected_vol - hole_vol
        print(f"[Step 2 - Holes] BoundingBox (x,y,z)=({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Holes] Volume={vol2:.2f} expected~={expected_vol2:.2f} (base - 2 cylinders)")
        print(f"[Step 2 - Holes] Cylindrical faces={cyl_faces} expected=2")
        ok_dims2 = (abs(bb2.xlen - L) < TOL) and (abs(bb2.ylen - W) < TOL) and (abs(bb2.zlen - T) < TOL)
        ok_vol2 = abs(vol2 - expected_vol2) / expected_vol2 < 0.02  # allow kernel tolerance
        print(f"[Step 2 - Holes] {'PASS' if (ok_dims2 and ok_vol2 and cyl_faces==2) else 'MISMATCH: holes step not as expected'}")
    
        # --- Final object verification ---
        final = result.val()
        bb_f = final.BoundingBox()
    
        assert abs(bb_f.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb_f.zlen}"
    
        # Ensure exactly one solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: one per through-hole in a prismatic block
        cyl_faces_f = result.faces("%Cylinder").size()
        assert cyl_faces_f == 2, f"Cylindrical faces: expected 2 (two through holes), got {cyl_faces_f}"
    
        # Volume check (box - 2 cylindrical holes)
        vol_f = final.Volume()
        expected_vol_f = expected_vol - (2.0 * math.pi * (hole_d/2.0)**2 * T)
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.02, (
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
        )
    
        # Basic placement sanity: hole centers should not exceed the part bounds in X
        assert end_margin > hole_d/2.0, (
            f"End margin too small: expected > hole radius ({hole_d/2.0}), got {end_margin}"
        )
        assert (L/2 - end_margin) >= 0, f"Hole center beyond mid: L/2 - end_margin must be >= 0, got {L/2 - end_margin}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00033624/gpt_generated.stl')
