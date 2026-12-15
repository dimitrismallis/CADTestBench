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
        # Parameters (mm)
        L = 120.0   # slab length (X)
        W = 60.0    # slab width  (Y)
        T = 6.0     # slab thickness (Z)
    
        leg_L = 20.0  # leg footprint length (X)
        leg_W = 30.0  # leg footprint width  (Y)
        leg_H = 40.0  # leg height (downward)
    
        inset = 10.0
        x_off = (L / 2.0) - (leg_L / 2.0) - inset  # symmetric inset from each end
    
        TOL = 1e-2
    
        # --- Step 1: Base slab (rectangle -> extrude small amount) ---
        # Place slab from z=0 to z=T
        slab = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        s1 = slab.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = L * W * T
        print("[Step 1 - Slab] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Slab] zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f} expected (0.00, {T:.2f})")
        print(f"[Step 1 - Slab] Volume: {vol1:.2f} expected {exp_vol1:.2f}")
        print(f"[Step 1 - Slab] Faces: {slab.faces().size()} expected 6")
        print(f"[Step 1 - Slab] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-T)<TOL and abs(bb1.zmin-0)<TOL and abs(bb1.zmax-T)<TOL) else 'MISMATCH'}")
    
        # --- Step 2: Two rectangular columns (legs) as separate solids, symmetrically placed ---
        # Make each leg span z in [-leg_H, 0] by creating from z=0..leg_H then translating down by leg_H.
        leg_proto = cq.Workplane("XY").box(leg_L, leg_W, leg_H, centered=(True, True, False)).translate((0, 0, -leg_H))
        leg_pos = leg_proto.translate((x_off, 0, 0))
        leg_neg = leg_proto.translate((-x_off, 0, 0))
    
        # Union slab + legs
        result = slab.union(leg_pos).union(leg_neg)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        exp_vol2 = exp_vol1 + 2.0 * (leg_L * leg_W * leg_H)
        exp_x = L
        exp_y = W
        exp_z = T + leg_H
        print("[Step 2 - Legs] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected ({exp_x:.2f}, {exp_y:.2f}, {exp_z:.2f})")
        print(f"[Step 2 - Legs] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f} expected ({-leg_H:.2f}, {T:.2f})")
        print(f"[Step 2 - Legs] Volume: {vol2:.2f} expected {exp_vol2:.2f}")
        print(f"[Step 2 - Legs] Faces: {result.faces().size()} (informational)")
        print(f"[Step 2 - Legs] Solids: {result.solids().size()} expected 1 (fused)")
        print(f"[Step 2 - Legs] PASS/MISMATCH: "
              f"{'PASS' if (abs(bb2.xlen-exp_x)<TOL and abs(bb2.ylen-exp_y)<TOL and abs(bb2.zlen-exp_z)<TOL and abs(bb2.zmin+leg_H)<TOL and abs(bb2.zmax-T)<TOL and result.solids().size()==1) else 'MISMATCH'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (T + leg_H)) < TOL, f"Overall Z length: expected {T+leg_H}, got {bb.zlen}"
    
        # Z extents
        assert abs(bb.zmax - T) < TOL, f"zmax: expected {T}, got {bb.zmax}"
        assert abs(bb.zmin - (-leg_H)) < TOL, f"zmin: expected {-leg_H}, got {bb.zmin}"
    
        # Single fused solid
        assert final.solids().size() == 1, f"Solids count: expected 1, got {final.solids().size()}"
    
        # Volume check (additive, no overlap volume since legs touch slab at a face)
        expected_vol = (L * W * T) + 2.0 * (leg_L * leg_W * leg_H)
        got_vol = solid.Volume()
        rel_err = abs(got_vol - expected_vol) / expected_vol
        assert rel_err < 1e-6, f"Volume: expected {expected_vol}, got {got_vol} (rel err {rel_err})"
    
        # Symmetry: COM should be on x=0 and y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass x: expected 0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass y: expected 0, got {com.y}"
    
        # Containment checks: inside leg and outside between legs, at mid leg height
        inside_leg_pt = (x_off, 0.0, -leg_H / 2.0)
        assert solid.isInside(inside_leg_pt, tolerance=1e-6), (
            f"Containment: expected point {inside_leg_pt} inside solid (leg interior)"
        )
    
        gap_pt = (0.0, 0.0, -leg_H / 2.0)
        assert not solid.isInside(gap_pt, tolerance=1e-6), (
            f"Containment: expected point {gap_pt} outside solid (gap between legs)"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997677/gpt_generated.stl')
