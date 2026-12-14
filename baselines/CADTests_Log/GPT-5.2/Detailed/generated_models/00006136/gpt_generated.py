import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        base = 1.04094
        height = 0.465517
        extrude_h = 0.75
    
        # Tolerances
        TOL = 1e-4
        tiny = 1e-3  # small thickness for debugging a "2D" profile safely
    
        expected_area = 0.5 * base * height
        expected_vol = expected_area * extrude_h
    
        # --- Step 1: Create 2D right-triangle profile and make a tiny-thickness prism for inspection ---
        tri_tiny = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .extrude(tiny)
        )
    
        # --- Debug: Step 1 ---
        s1 = tri_tiny.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = expected_area * tiny
        print("[Step 1 - Triangle profile (tiny extrude)] BoundingBox "
              f"xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f} "
              f"(expected {base:.6f}, {height:.6f}, {tiny:.6f})")
        print(f"[Step 1 - Triangle profile (tiny extrude)] Volume={vol1:.12f} (expected {expected_vol1:.12f})")
        print(f"[Step 1 - Triangle profile (tiny extrude)] Faces={tri_tiny.faces().size()} (expected 5)")
        print(f"[Step 1 - Triangle profile (tiny extrude)] Solids={tri_tiny.solids().size()} (expected 1)")
        print("[Step 1 - Triangle profile (tiny extrude)] "
              f"{'PASS' if abs(bb1.xlen-base) < 1e-3 and abs(bb1.ylen-height) < 1e-3 and abs(bb1.zlen-tiny) < 1e-6 else 'MISMATCH: tiny prism dimensions'}")
    
        # --- Step 2: Extrude triangle by the required height to form final 3D object ---
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        print("[Step 2 - Final extrude] BoundingBox "
              f"xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f} "
              f"(expected {base:.6f}, {height:.6f}, {extrude_h:.6f})")
        print(f"[Step 2 - Final extrude] Volume={vol2:.12f} (expected {expected_vol:.12f})")
        print(f"[Step 2 - Final extrude] Faces={result.faces().size()} (expected 5: 2 triangles + 3 side faces)")
        print(f"[Step 2 - Final extrude] Solids={result.solids().size()} (expected 1)")
        print("[Step 2 - Final extrude] "
              f"{'PASS' if abs(bb2.xlen-base) < 1e-3 and abs(bb2.ylen-height) < 1e-3 and abs(bb2.zlen-extrude_h) < 1e-3 else 'MISMATCH: final prism dimensions'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(bb.xlen - base) < TOL, f"Overall X length: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Overall Z length: expected {extrude_h}, got {bb.zlen}"
    
        # Triangular prism (no cuts) should have 5 faces
        assert result.faces().size() == 5, f"Face count: expected 5, got {result.faces().size()}"
    
        # No cylinders expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check (very tight tolerance; geometry is simple)
        assert abs(vol - expected_vol) < 1e-8, f"Volume: expected {expected_vol}, got {vol}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00006136/gpt_generated.stl')
