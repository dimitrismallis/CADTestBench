import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        base_len = 0.75
        base_w = 0.658737
        base_h = 0.284211
    
        step_len = 0.347368
        step_w = base_w
        step_h = 0.135789
    
        total_h = base_h + step_h
        TOL = 1e-5
    
        # --- Step 1: Base level as a rectangular prism ---
        base = (
            cq.Workplane("XY")
            .box(base_len, base_w, base_h, centered=True)
            .translate((0, 0, base_h / 2.0))  # bottom at z=0
        )
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        print(f"[Step 1 - Base prism] BoundingBox (x,y,z): {bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}")
        print(f"[Step 1 - Base prism] Expected (x,y,z): {base_len:.6f}, {base_w:.6f}, {base_h:.6f}")
        print(f"[Step 1 - Base prism] zmin={bb1.zmin:.6f} (expected ~0.000000), zmax={bb1.zmax:.6f} (expected ~{base_h:.6f})")
        print(f"[Step 1 - Base prism] Volume: {base.val().Volume():.9f} (expected {base_len*base_w*base_h:.9f})")
        print(f"[Step 1 - Base prism] Faces: {base.faces().size()} (expected 6)")
        ok1 = (
            abs(bb1.xlen - base_len) < 1e-6 and
            abs(bb1.ylen - base_w) < 1e-6 and
            abs(bb1.zlen - base_h) < 1e-6 and
            abs(bb1.zmin - 0.0) < 1e-6
        )
        print(f"[Step 1 - Base prism] {'PASS' if ok1 else 'MISMATCH: base dimensions/placement wrong'}")
    
        # --- Step 2: Second step prism on top of base ---
        step = (
            cq.Workplane("XY")
            .box(step_len, step_w, step_h, centered=True)
            .translate((0, 0, base_h + step_h / 2.0))  # sits on top of base
        )
    
        # --- Debug: Step 2 ---
        bb2 = step.val().BoundingBox()
        print(f"[Step 2 - Step prism] BoundingBox (x,y,z): {bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}")
        print(f"[Step 2 - Step prism] Expected (x,y,z): {step_len:.6f}, {step_w:.6f}, {step_h:.6f}")
        print(f"[Step 2 - Step prism] zmin={bb2.zmin:.6f} (expected ~{base_h:.6f}), zmax={bb2.zmax:.6f} (expected ~{total_h:.6f})")
        print(f"[Step 2 - Step prism] Volume: {step.val().Volume():.9f} (expected {step_len*step_w*step_h:.9f})")
        print(f"[Step 2 - Step prism] Faces: {step.faces().size()} (expected 6)")
        ok2 = (
            abs(bb2.xlen - step_len) < 1e-6 and
            abs(bb2.ylen - step_w) < 1e-6 and
            abs(bb2.zlen - step_h) < 1e-6 and
            abs(bb2.zmin - base_h) < 1e-6
        )
        print(f"[Step 2 - Step prism] {'PASS' if ok2 else 'MISMATCH: step dimensions/placement wrong'}")
    
        # --- Step 3: Union to create connected two-step pedestal ---
        result = base.union(step)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        expected_vol = base_len * base_w * base_h + step_len * step_w * step_h
        print(f"[Step 3 - Union pedestal] BoundingBox (x,y,z): {bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}")
        print(f"[Step 3 - Union pedestal] Expected (x,y,z): {base_len:.6f}, {base_w:.6f}, {total_h:.6f}")
        print(f"[Step 3 - Union pedestal] zmin={bb3.zmin:.6f} (expected ~0.000000), zmax={bb3.zmax:.6f} (expected ~{total_h:.6f})")
        print(f"[Step 3 - Union pedestal] Volume: {result.val().Volume():.9f} (expected {expected_vol:.9f})")
        print(f"[Step 3 - Union pedestal] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 3 - Union pedestal] Faces: {result.faces().size()} (informational; union may change count)")
        ok3 = (
            abs(bb3.xlen - base_len) < 1e-6 and
            abs(bb3.ylen - base_w) < 1e-6 and
            abs(bb3.zlen - total_h) < 1e-6 and
            result.solids().size() == 1
        )
        print(f"[Step 3 - Union pedestal] {'PASS' if ok3 else 'MISMATCH: final pedestal bbox/solids wrong'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - base_len) < TOL, f"Overall X length expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - base_w) < TOL, f"Overall Y width expected {base_w}, got {bb.ylen}"
        assert abs(bb.zlen - total_h) < TOL, f"Overall Z height expected {total_h}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"Expected bottom at z=0, got zmin={bb.zmin}"
        assert abs(bb.zmax - total_h) < TOL, f"Expected top at z={total_h}, got zmax={bb.zmax}"
    
        vol = solid.Volume()
        assert abs(vol - expected_vol) / expected_vol < 1e-3, f"Volume expected {expected_vol}, got {vol}"
    
        # Centering checks: should be centered in X and Y
        c = solid.Center()
        assert abs(c.x) < TOL, f"Expected centered in X (center.x≈0), got {c.x}"
        assert abs(c.y) < TOL, f"Expected centered in Y (center.y≈0), got {c.y}"
    
        # Expected Z center of mass from two stacked prisms (union with no overlap volume)
        V1 = base_len * base_w * base_h
        z1 = base_h / 2.0
        V2 = step_len * step_w * step_h
        z2 = base_h + step_h / 2.0
        expected_cz = (V1 * z1 + V2 * z2) / (V1 + V2)
        assert abs(c.z - expected_cz) < 1e-4, f"Expected center.z≈{expected_cz}, got {c.z}"
    
        # Planar-only shape
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Expected all faces planar; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00671873/gpt_generated.stl')
