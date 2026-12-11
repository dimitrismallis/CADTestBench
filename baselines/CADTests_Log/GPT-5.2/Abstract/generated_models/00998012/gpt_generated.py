import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        base_L = 80.0
        base_W = 50.0
        base_H = 12.0
    
        boss_H = 18.0
    
        boss_L = 35.0
        boss_W = 30.0
        arm_t  = 10.0
    
        # Expected volumes
        base_vol = base_L * base_W * base_H
        l_area = boss_L * boss_W - (boss_L - arm_t) * (boss_W - arm_t)
        expected_total_vol = base_vol + l_area * boss_H
    
        # Debug helper
        def dbg(tag: str, wp: cq.Workplane, exp_dims=None, exp_vol=None):
            sh = wp.val()
            bb = sh.BoundingBox()
            print(f"[{tag}] BB x,y,z = {bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f}"
                  + (f" (exp {exp_dims[0]:.2f}, {exp_dims[1]:.2f}, {exp_dims[2]:.2f})" if exp_dims else ""))
            v = sh.Volume()
            print(f"[{tag}] Volume = {v:.2f}" + (f" (exp {exp_vol:.2f})" if exp_vol is not None else ""))
            print(f"[{tag}] Faces = {wp.faces().size()} (info)")
            ok = True
            if exp_dims:
                ok = ok and (abs(bb.xlen-exp_dims[0]) < 1e-3 and abs(bb.ylen-exp_dims[1]) < 1e-3 and abs(bb.zlen-exp_dims[2]) < 1e-3)
            if exp_vol is not None:
                ok = ok and (abs(v-exp_vol)/max(exp_vol,1e-9) < 1e-6)
            print(f"[{tag}] {'PASS' if ok else 'MISMATCH: unexpected state'}")
    
        # -----------------------
        # Step 1: Base block
        # -----------------------
        result = cq.Workplane("XY").rect(base_L, base_W).extrude(base_H)
    
        # --- Debug: Step 1 ---
        dbg("Step 1 - Base", result, exp_dims=(base_L, base_W, base_H), exp_vol=base_vol)
        print(f"[Step 1 - Base] Planar faces: {result.faces('%Plane').size()} (expected 6)")
    
        # -----------------------
        # Step 2: Outer boss at +X,+Y top corner using explicit plane
        # Use a plane whose origin is exactly at the base's +X,+Y corner on the top surface,
        # and whose +x/+y directions point toward -X/-Y in global coordinates.
        # -----------------------
        corner_x = base_L / 2.0
        corner_y = base_W / 2.0
    
        boss_plane = cq.Plane(
            origin=(corner_x, corner_y, base_H),
            xDir=(-1, 0, 0),   # sketch +X goes toward global -X
            normal=(0, 0, 1)   # +Z up
        )
        wp_boss = cq.Workplane(boss_plane)
    
        # Outer rectangle: from (0,0) to (boss_L,boss_W) in sketch space
        result = (
            result
            .union(
                wp_boss
                .rect(boss_L, boss_W, centered=False)
                .extrude(boss_H)
            )
        )
    
        # --- Debug: Step 2 ---
        outer_boss_vol = base_vol + boss_L * boss_W * boss_H
        dbg("Step 2 - Outer Boss Added", result, exp_dims=(base_L, base_W, base_H + boss_H), exp_vol=outer_boss_vol)
        print(f"[Step 2 - Outer Boss Added] Planar faces: {result.faces('%Plane').size()} (info)")
    
        # -----------------------
        # Step 3: Inner cut to form L shape, from boss top down boss_H
        # Use explicit plane at z=base_H+boss_H with same corner origin and xDir.
        # -----------------------
        cut_plane = cq.Plane(
            origin=(corner_x, corner_y, base_H + boss_H),
            xDir=(-1, 0, 0),
            normal=(0, 0, 1)
        )
        wp_cut = cq.Workplane(cut_plane)
    
        inner_L = boss_L - arm_t
        inner_W = boss_W - arm_t
    
        # Place inner cut rectangle offset by arm thickness from the corner:
        # In sketch coords, outer occupies x:[0,boss_L], y:[0,boss_W]
        # Inner void should occupy x:[arm_t,boss_L], y:[arm_t,boss_W]
        result = (
            result
            .cut(
                wp_cut
                .center(arm_t, arm_t)
                .rect(inner_L, inner_W, centered=False)
                .extrude(-boss_H)  # extrude downward for cutting
            )
        )
    
        # --- Debug: Step 3 ---
        dbg("Step 3 - Inner Cut (L Shape)", result, exp_dims=(base_L, base_W, base_H + boss_H), exp_vol=expected_total_vol)
        print(f"[Step 3 - Inner Cut (L Shape)] Planar faces: {result.faces('%Plane').size()} (info)")
        print(f"[Step 3 - Inner Cut (L Shape)] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
    
        # -----------------------
        # Final object verification
        # -----------------------
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Overall extents (base centered due to .rect then extrude; z from 0 to base_H+boss_H)
        assert abs(bb.xlen - base_L) < TOL, f"Overall X expected {base_L}, got {bb.xlen}"
        assert abs(bb.ylen - base_W) < TOL, f"Overall Y expected {base_W}, got {bb.ylen}"
        assert abs(bb.zlen - (base_H + boss_H)) < TOL, f"Overall Z expected {base_H + boss_H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"zmin expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (base_H + boss_H)) < TOL, f"zmax expected {base_H + boss_H}, got {bb.zmax}"
    
        # Volume
        vol = solid.Volume()
        assert abs(vol - expected_total_vol) / expected_total_vol < 1e-5, f"Volume expected {expected_total_vol}, got {vol}"
    
        # L-feature should increase planar face count beyond 6
        assert result.faces("%Plane").size() > 6, f"Expected >6 planar faces, got {result.faces('%Plane').size()}"
    
        # COM shifts toward +X,+Y due to boss in that corner
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0 and com.y > 0, f"Expected COM x>0,y>0, got ({com.x},{com.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998012/gpt_generated.stl')
