import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided by user)
        height = 0.01463
        outer_d = 1.5
        inner_d = 1.45232
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        TOL = 1e-5  # geometric tolerance for dims; volume tolerance handled separately
    
        # --- Step 1: Outer cylinder (disk) ---
        result = cq.Workplane("XY").cylinder(height, outer_r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_outer_vol = math.pi * (outer_r ** 2) * height
        print("[Step 1 - Outer cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.8f}, {bb1.ylen:.8f}, {bb1.zlen:.8f}) "
              f"expected approx ({outer_d:.8f}, {outer_d:.8f}, {height:.8f})")
        print(f"[Step 1 - Outer cylinder] Volume: {s1.Volume():.10f} expected {expected_outer_vol:.10f}")
        print(f"[Step 1 - Outer cylinder] Faces: {result.faces().size()} (expected 3 for a cylinder)")
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 1)")
        step1_pass = (abs(bb1.xlen - outer_d) < 1e-3 and abs(bb1.zlen - height) < 1e-6)
        print(f"[Step 1 - Outer cylinder] {'PASS' if step1_pass else 'MISMATCH: outer cylinder dims unexpected'}")
    
        # --- Step 2: Cut inner through-hole ---
        # Use a workplane on the top face; hole() cuts through the solid if depth is None (thru)
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(inner_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_ring_vol = math.pi * (outer_r ** 2 - inner_r ** 2) * height
        print("[Step 2 - Inner hole] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.8f}, {bb2.ylen:.8f}, {bb2.zlen:.8f}) "
              f"expected approx ({outer_d:.8f}, {outer_d:.8f}, {height:.8f})")
        print(f"[Step 2 - Inner hole] Volume: {s2.Volume():.10f} expected {expected_ring_vol:.10f}")
        print(f"[Step 2 - Inner hole] Total faces: {result.faces().size()} (expected 4: 2 annular planes + 2 cylinders)")
        print(f"[Step 2 - Inner hole] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 2: OD + ID)")
        step2_pass = (
            abs(bb2.xlen - outer_d) < 1e-3 and
            abs(bb2.ylen - outer_d) < 1e-3 and
            abs(bb2.zlen - height) < 1e-6 and
            result.faces("%Cylinder").size() == 2
        )
        print(f"[Step 2 - Inner hole] {'PASS' if step2_pass else 'MISMATCH: ring geometry unexpected'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Dimensional checks
        assert abs(bb.xlen - outer_d) < 1e-4, f"Outer diameter (bbox xlen): expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < 1e-4, f"Outer diameter (bbox ylen): expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-6, f"Height (bbox zlen): expected {height}, got {bb.zlen}"
    
        # Topology checks (robust for a simple ring)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (OD+ID), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check (allow a small relative tolerance for kernel tessellation/tolerances)
        actual_vol = solid.Volume()
        expected_vol = expected_ring_vol
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else abs(actual_vol - expected_vol)
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Sanity: center-of-mass should be near origin in XY and mid-height in Z (model is centered by default)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"COM XY: expected near (0,0), got ({com.x},{com.y})"
        assert abs(com.z) < 1e-6, f"COM Z: expected near 0 (symmetric about XY), got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00005358/gpt_generated.stl')
