import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def _stats(wp: cq.Workplane, label: str, expected_dims=None, expected_vol=None):
        obj = wp.val()
        bb = obj.BoundingBox()
        vol = obj.Volume()
        print(f"[{label}] solids={wp.solids().size()} faces={wp.faces().size()} edges={wp.edges().size()}")
        print(f"[{label}] BB (x,y,z)=({bb.xlen:.2f},{bb.ylen:.2f},{bb.zlen:.2f})"
              + (f" expected=({expected_dims[0]:.2f},{expected_dims[1]:.2f},{expected_dims[2]:.2f})" if expected_dims else ""))
        print(f"[{label}] Volume={vol:.2f}" + (f" expected~={expected_vol:.2f}" if expected_vol is not None else ""))
        if expected_dims:
            ok = (abs(bb.xlen-expected_dims[0]) < 0.2 and abs(bb.ylen-expected_dims[1]) < 0.2 and abs(bb.zlen-expected_dims[2]) < 0.2)
            print(f"[{label}] PASS/MISMATCH: {'PASS' if ok else 'MISMATCH'}")
        return bb, vol
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        W = 120.0   # overall X width
        D = 50.0    # overall Y depth
        H = 35.0    # Z height of the bench block
    
        leg_w = 20.0        # X thickness of each vertical leg
        bridge_h = 16.0     # Y thickness of the bridge
    
        fillet_r = 2.0
    
        # Derived
        gap = W - 2 * leg_w
        bridge_w = gap
        left_xc = -(W / 2 - leg_w / 2)
        right_xc = +(W / 2 - leg_w / 2)
    
        # --- Step 1: Create 3 solids corresponding to the "h" components (two legs + bridge) ---
        # Build each as a box centered on its own origin, then translate into place.
        left_leg = cq.Workplane("XY").box(leg_w, D, H, centered=True).translate((left_xc, 0, H/2))
        right_leg = cq.Workplane("XY").box(leg_w, D, H, centered=True).translate((right_xc, 0, H/2))
        bridge = cq.Workplane("XY").box(bridge_w, bridge_h, H, centered=True).translate((0, 0, H/2))
    
        # Union them into one "h" bench body
        bench_raw = left_leg.union(right_leg).union(bridge)
    
        # --- Debug: Step 1 ---
        expected_area = 2 * leg_w * D + bridge_w * bridge_h
        expected_vol_raw = expected_area * H
        _stats(bench_raw, "Step 1 - Union 3 boxes into 'h' bench body",
               expected_dims=(W, D, H),
               expected_vol=expected_vol_raw)
        print(f"[Step 1 - Union 3 boxes into 'h' bench body] %Plane faces={bench_raw.faces('%Plane').size()} (expected > 0)")
    
        # --- Step 2: Fillet the vertical edges to make it more bench-like ---
        bench_f = bench_raw.edges("|Z").fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        bb2, vol2 = _stats(bench_f, "Step 2 - Fillet vertical edges",
                          expected_dims=(W, D, H),
                          expected_vol=None)
        cyl_faces = bench_f.faces("%Cylinder").size()
        print(f"[Step 2 - Fillet vertical edges] Cylindrical faces={cyl_faces} expected > 0 => {'PASS' if cyl_faces>0 else 'MISMATCH'}")
        print(f"[Step 2 - Fillet vertical edges] Volume after fillet={vol2:.2f} expected < {expected_vol_raw:.2f} => {'PASS' if vol2 < expected_vol_raw else 'MISMATCH'}")
    
        result = bench_f
    
        # --- Final object verification ---
        TOL = 1e-2
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Overall extents: should match intended footprint and height (fillets should not change BB)
        assert abs(bb.xlen - W) < 0.2, f"Overall X length: expected ~{W}, got {bb.xlen}"
        assert abs(bb.ylen - D) < 0.2, f"Overall Y length: expected ~{D}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 0.2, f"Overall Z height: expected ~{H}, got {bb.zlen}"
    
        # Volume: fillet reduces volume, but not too much
        expected_area = 2 * leg_w * D + bridge_w * bridge_h
        expected_vol_raw = expected_area * H
        assert vol < expected_vol_raw, f"Expected filleted volume < raw {expected_vol_raw:.2f}, got {vol:.2f}"
        assert vol > expected_vol_raw * 0.90, f"Volume too small after fillet: expected > {expected_vol_raw*0.90:.2f}, got {vol:.2f}"
    
        # Face types
        assert result.faces("%Plane").size() >= 2, f"Expected planar faces >= 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() > 0, f"Expected cylindrical faces from fillets, got {result.faces('%Cylinder').size()}"
    
        # Centering (shape is symmetric in X and Y; Z from 0..H)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < 1e-6, f"COM X not centered: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"COM Y not centered: expected ~0, got {com.y}"
        assert 0 < com.z < H, f"COM Z out of range: expected between 0 and {H}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00037135/gpt_generated.stl')
