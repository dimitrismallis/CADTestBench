import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _wp_stats(label: str, wp: cq.Workplane, expected_dims=None, expected_volume=None):
        try:
            v = wp.val()
        except Exception as e:
            print(f"[{label}] ERROR: wp.val() failed: {e}")
            return
        try:
            bb = v.BoundingBox()
            print(f"[{label}] BB (xlen,ylen,zlen)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f})")
            print(f"[{label}] BB mins=({bb.xmin:.6f},{bb.ymin:.6f},{bb.zmin:.6f}) maxs=({bb.xmax:.6f},{bb.ymax:.6f},{bb.zmax:.6f})")
            if expected_dims is not None:
                ex, ey, ez = expected_dims
                ok = (abs(bb.xlen-ex) < 1e-6 and abs(bb.ylen-ey) < 1e-6 and abs(bb.zlen-ez) < 1e-6)
                print(f"[{label}] Expected dims=({ex:.6f},{ey:.6f},{ez:.6f}) -> {'PASS' if ok else 'MISMATCH: dims'}")
        except Exception as e:
            print(f"[{label}] ERROR: BoundingBox failed: {e}")
            return
    
        try:
            vol = v.Volume()
            print(f"[{label}] Volume={vol:.9f}")
            if expected_volume is not None:
                okv = abs(vol - expected_volume) / expected_volume < 1e-4 if expected_volume else abs(vol-expected_volume) < 1e-9
                print(f"[{label}] Expected volume≈{expected_volume:.9f} -> {'PASS' if okv else 'MISMATCH: volume'}")
        except Exception as e:
            print(f"[{label}] ERROR: Volume failed: {e}")
    
        try:
            print(f"[{label}] Faces={wp.faces().size()} Edges={wp.edges().size()} Solids={wp.solids().size()}")
        except Exception as e:
            print(f"[{label}] ERROR: topology counts failed: {e}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        L = 0.9375
        W = 1.5
        H = 0.375
    
        arm_thk = 0.234375   # short arm length / thickness
        arm_h = 0.328125     # short arm height; also L-block height
        l_extrude = arm_h
    
        # --- Step 1: Base block ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        exp_vol1 = L * W * H
        _wp_stats("[Step 1 - Base block]", result, expected_dims=(L, W, H), expected_volume=exp_vol1)
    
        # --- Step 2: L-profile on top face (workplane 2D), then extrude ---
        x_corner = L / 2.0
        y_corner = W / 2.0
    
        long_arm_center = (0.0, y_corner - arm_thk / 2.0)                       # rect L x arm_thk
        short_arm_center = (x_corner - arm_thk / 2.0, y_corner - arm_h / 2.0)   # rect arm_thk x arm_h
    
        # L area (union of rectangles with overlap)
        l_area = (L * arm_thk) + (arm_thk * arm_h) - (arm_thk * arm_thk)
        exp_vol2 = exp_vol1 + l_area * l_extrude
    
        # Build pending wires on the top face workplane, then extrude once
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(long_arm_center[0], long_arm_center[1]).rect(L, arm_thk)
            .center(short_arm_center[0] - long_arm_center[0], short_arm_center[1] - long_arm_center[1]).rect(arm_thk, arm_h)
            .extrude(l_extrude, combine=True)
        )
    
        # --- Debug: Step 2 ---
        _wp_stats("[Step 2 - Add L block]", result, expected_dims=(L, W, H + l_extrude), expected_volume=exp_vol2)
    
        # --- Step 3: Translate vertically by half the base height ---
        result = result.translate((0, 0, H / 2.0))
    
        # --- Debug: Step 3 ---
        _wp_stats("[Step 3 - Z translate]", result, expected_dims=(L, W, H + l_extrude), expected_volume=exp_vol2)
        bb3 = result.val().BoundingBox()
        exp_zmin3 = 0.0
        exp_zmax3 = H + l_extrude
        okz = (abs(bb3.zmin - exp_zmin3) < 1e-6 and abs(bb3.zmax - exp_zmax3) < 1e-6)
        print(f"[Step 3 - Z translate] Expected zmin={exp_zmin3:.6f}, zmax={exp_zmax3:.6f} -> {'PASS' if okz else 'MISMATCH: z extents'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < 1e-6, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-6, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + l_extrude)) < 1e-6, f"Overall Z length: expected {H + l_extrude}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < 1e-6, f"Z min after translation: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (H + l_extrude)) < 1e-6, f"Z max after translation: expected {H + l_extrude}, got {bb.zmax}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        actual_volume = solid.Volume()
        rel_err = abs(actual_volume - exp_vol2) / exp_vol2 if exp_vol2 else 0.0
        assert rel_err < 1e-4, f"Volume: expected {exp_vol2}, got {actual_volume} (rel_err={rel_err})"
    
        assert result.faces("%Plane").size() >= 6, f"Expected >=6 planar faces, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998012/gpt_generated.stl')
