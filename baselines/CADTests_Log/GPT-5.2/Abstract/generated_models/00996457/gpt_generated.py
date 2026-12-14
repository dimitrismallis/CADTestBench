import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        R_outer = 20.0
        R_inner = 8.0
        center_sep = 20.0       # overlap if < 2*R_outer
        thickness = 10.0
    
        TOL = 1e-2
    
        c1 = (-center_sep / 2.0, 0.0)
        c2 = ( center_sep / 2.0, 0.0)
    
        def dbg(label: str, wp: cq.Workplane, exp_dims=None, exp_vol=None):
            sh = wp.val()
            bb = sh.BoundingBox()
            print(f"[{label}] BB: xlen={bb.xlen:.2f}, ylen={bb.ylen:.2f}, zlen={bb.zlen:.2f}")
            if exp_dims is not None:
                ex, ey, ez = exp_dims
                ok = (abs(bb.xlen - ex) < 0.2) and (abs(bb.ylen - ey) < 0.2) and (abs(bb.zlen - ez) < 0.05)
                print(f"[{label}] Expected dims: x={ex:.2f}, y={ey:.2f}, z={ez:.2f}")
                print(f"[{label}] {'PASS' if ok else 'MISMATCH: dims'}")
            vol = sh.Volume()
            print(f"[{label}] Volume: {vol:.2f}")
            if exp_vol is not None:
                okv = abs(vol - exp_vol) / max(exp_vol, 1e-9) < 0.05
                print(f"[{label}] Expected volume: {exp_vol:.2f}")
                print(f"[{label}] {'PASS' if okv else 'MISMATCH: volume'}")
            print(f"[{label}] Solids: {wp.solids().size()}  Faces: {wp.faces().size()}  CylFaces: {wp.faces('%Cylinder').size()}")
    
        # --- Step 1: Create first outer cylinder (represents first circle extruded) ---
        outer1 = cq.Workplane("XY").center(c1[0], c1[1]).cylinder(thickness, R_outer, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        dbg(
            "Step 1 - Outer cylinder 1",
            outer1,
            exp_dims=(2 * R_outer, 2 * R_outer, thickness),
            exp_vol=math.pi * (R_outer ** 2) * thickness
        )
    
        # --- Step 2: Union with second outer cylinder (overlap creates lens shape) ---
        outer2 = cq.Workplane("XY").center(c2[0], c2[1]).cylinder(thickness, R_outer, centered=(True, True, False))
        outer = outer1.union(outer2)
    
        # --- Debug: Step 2 ---
        exp_x = center_sep + 2 * R_outer
        exp_y = 2 * R_outer
        dbg(
            "Step 2 - Outer union (lens solid)",
            outer,
            exp_dims=(exp_x, exp_y, thickness),
            exp_vol=None  # overlap makes exact volume non-trivial
        )
        bb2 = outer.val().BoundingBox()
        pass_overlap = (abs(bb2.xlen - exp_x) < 0.2) and (abs(bb2.ylen - exp_y) < 0.2)
        print(f"[Step 2 - Outer union (lens solid)] {'PASS' if pass_overlap else 'MISMATCH: outer union footprint'}")
    
        # --- Step 3: Create inner (cut) union of two smaller cylinders, same centers ---
        inner1 = cq.Workplane("XY").center(c1[0], c1[1]).cylinder(thickness, R_inner, centered=(True, True, False))
        inner2 = cq.Workplane("XY").center(c2[0], c2[1]).cylinder(thickness, R_inner, centered=(True, True, False))
        inner = inner1.union(inner2)
    
        # --- Debug: Step 3 ---
        exp_xi = center_sep + 2 * R_inner
        exp_yi = 2 * R_inner
        dbg(
            "Step 3 - Inner union (cut tool)",
            inner,
            exp_dims=(exp_xi, exp_yi, thickness),
            exp_vol=None
        )
    
        # --- Step 4: Cut the inner union out of the outer union to create a through-hole void ---
        result = outer.cut(inner)
    
        # --- Debug: Step 4 ---
        vol_outer = outer.val().Volume()
        vol_final = result.val().Volume()
        dbg("Step 4 - Final after cut", result, exp_dims=(exp_x, exp_y, thickness), exp_vol=None)
        print(f"[Step 4 - Final after cut] Volume outer={vol_outer:.2f}, final={vol_final:.2f} (expected final < outer)")
        print(f"[Step 4 - Final after cut] {'PASS' if vol_final < vol_outer else 'MISMATCH: cut did not reduce volume'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bbF = solid.BoundingBox()
    
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        assert abs(bbF.xlen - exp_x) < 0.2, f"Overall X: expected ~{exp_x}, got {bbF.xlen}"
        assert abs(bbF.ylen - exp_y) < 0.2, f"Overall Y: expected ~{exp_y}, got {bbF.ylen}"
        assert abs(bbF.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bbF.zlen}"
    
        assert vol_final > 0, f"Final volume: expected > 0, got {vol_final}"
        assert vol_final < vol_outer, f"Final volume: expected < outer volume {vol_outer}, got {vol_final}"
    
        # Through cut should produce cylindrical faces for both outer sidewalls and inner hole sidewalls.
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces >= 4, f"Cylindrical faces: expected >= 4 (outer + inner walls), got {cyl_faces}"
    
        # Symmetry: center of mass should be near x=0, y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.2, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 0.2, f"Center of mass Y: expected ~0, got {com.y}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00996457/gpt_generated.stl')
