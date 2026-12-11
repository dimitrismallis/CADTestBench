import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------
        # Parameters (mm)
        # -----------------------
        base_size = 40.0          # bottom square side length
        top_size = 34.0           # top square side length (slightly smaller)
        h = 2.0                   # "marginal" extrude height for each level
    
        TOL = 1e-3
    
        # -----------------------
        # Step 1: Base square sketch + extrude
        # -----------------------
        result = cq.Workplane("XY").rect(base_size, base_size).extrude(h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = base_size * base_size * h
        print(f"[Step 1 - Base extrude] BB (x,y,z)=({bb1.xlen:.3f},{bb1.ylen:.3f},{bb1.zlen:.3f}) expected=({base_size:.3f},{base_size:.3f},{h:.3f})")
        print(f"[Step 1 - Base extrude] Volume={vol1:.3f} expected={expected_vol1:.3f}")
        print(f"[Step 1 - Base extrude] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base extrude] Planar faces={result.faces('%Plane').size()} expected=6")
        print(f"[Step 1 - Base extrude] PASS/MISMATCH: {'PASS' if (abs(bb1.xlen-base_size)<TOL and abs(bb1.ylen-base_size)<TOL and abs(bb1.zlen-h)<TOL) else 'MISMATCH'}")
    
        # -----------------------
        # Step 2: Top (smaller) square sketch on top face + extrude same height
        # -----------------------
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(top_size, top_size)
            .extrude(h)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2 = expected_vol1 + (top_size * top_size * h)
        print(f"[Step 2 - Top tier extrude] BB (x,y,z)=({bb2.xlen:.3f},{bb2.ylen:.3f},{bb2.zlen:.3f}) expected=({base_size:.3f},{base_size:.3f},{2*h:.3f})")
        print(f"[Step 2 - Top tier extrude] Volume={vol2:.3f} expected={expected_vol2:.3f}")
        print(f"[Step 2 - Top tier extrude] Total faces={result.faces().size()} (informational)")
        print(f"[Step 2 - Top tier extrude] Planar faces={result.faces('%Plane').size()} (informational)")
        print(f"[Step 2 - Top tier extrude] PASS/MISMATCH: {'PASS' if (abs(bb2.xlen-base_size)<TOL and abs(bb2.ylen-base_size)<TOL and abs(bb2.zlen-2*h)<TOL) else 'MISMATCH'}")
    
        # -----------------------
        # Final object verification
        # -----------------------
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall extents: X/Y controlled by base square; Z is 2*h
        assert abs(bb.xlen - base_size) < TOL, f"Overall X length: expected {base_size}, got {bb.xlen}"
        assert abs(bb.ylen - base_size) < TOL, f"Overall Y length: expected {base_size}, got {bb.ylen}"
        assert abs(bb.zlen - 2*h) < TOL, f"Overall Z height: expected {2*h}, got {bb.zlen}"
    
        # Should be centered at origin in X/Y (since sketches are centered)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected (~0,~0), got ({c.x},{c.y})"
    
        # Volume should be sum of two prisms (they just touch; no overlap)
        expected_total_vol = (base_size * base_size * h) + (top_size * top_size * h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 1e-6, (
            f"Volume: expected {expected_total_vol}, got {actual_vol}"
        )
    
        # Sanity checks on face types
        assert final.faces("%Plane").size() == final.faces().size(), (
            f"Expected all faces planar for a stepped prism, "
            f"but got planar={final.faces('%Plane').size()} total={final.faces().size()}"
        )
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00676218/gpt_generated.stl')
