import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_annulus_profile(outer_r: float, inner_r: float) -> cq.Workplane:
        return cq.Workplane("XY").circle(outer_r).circle(inner_r)
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_d = 40.0
        inner_d = 20.0
        height = 10.0
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        TOL = 1e-2
        expected_area = math.pi * (outer_r**2 - inner_r**2)
    
        # --- Step 1: Debug annulus profile via epsilon extrude (disposable) ---
        eps = 0.1
        ring_eps = create_annulus_profile(outer_r, inner_r).extrude(eps)
    
        # --- Debug: Step 1 ---
        bb1 = ring_eps.val().BoundingBox()
        vol1 = ring_eps.val().Volume()
        expected_vol1 = expected_area * eps
        cyl_faces1 = ring_eps.faces("%Cylinder").size()
        print(f"[Step 1 - Annulus profile (epsilon extrude)] BB: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected z≈{eps:.2f})")
        print(f"[Step 1 - Annulus profile (epsilon extrude)] Volume: {vol1:.3f} (expected ≈ {expected_vol1:.3f})")
        print(f"[Step 1 - Annulus profile (epsilon extrude)] Faces: total={ring_eps.faces().size()}, planar={ring_eps.faces('%Plane').size()}, cyl={cyl_faces1} (expected cyl=2)")
        print(
            f"[Step 1 - Annulus profile (epsilon extrude)] "
            f"{'PASS' if abs(bb1.xlen-outer_d) < TOL and abs(bb1.ylen-outer_d) < TOL and abs(bb1.zlen-eps) < TOL and abs(vol1-expected_vol1)/expected_vol1 < 0.02 and cyl_faces1==2 else 'MISMATCH: profile/epsilon solid not as expected'}"
        )
    
        # --- Step 2: Final extrude (fresh profile) ---
        result = create_annulus_profile(outer_r, inner_r).extrude(height)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = expected_area * height
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Final extrude] BB: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected {outer_d:.2f} x {outer_d:.2f} x {height:.2f})")
        print(f"[Step 2 - Final extrude] Volume: {vol2:.3f} (expected ≈ {expected_vol2:.3f})")
        print(f"[Step 2 - Final extrude] Faces: total={result.faces().size()}, planar={result.faces('%Plane').size()}, cyl={cyl_faces2} (expected cyl=2)")
        print(
            f"[Step 2 - Final extrude] "
            f"{'PASS' if abs(bb2.xlen-outer_d) < TOL and abs(bb2.ylen-outer_d) < TOL and abs(bb2.zlen-height) < TOL and abs(vol2-expected_vol2)/expected_vol2 < 0.02 and cyl_faces2==2 else 'MISMATCH: final solid not as expected'}"
        )
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        # Extrude goes from z=0 to z=height by default => centroid at z=height/2
        c = result.val().Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z - height / 2.0) < TOL, (
            f"Center: expected near (0,0,{height/2.0}), got ({c.x},{c.y},{c.z})"
        )
    
        assert result.faces("%Cylinder").size() == 2, (
            f"Expected 2 cylindrical faces (OD+ID), got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() == 2, (
            f"Expected 2 planar faces (top+bottom), got {result.faces('%Plane').size()}"
        )
    
        expected_vol = expected_area * height
        assert abs(vol - expected_vol) / expected_vol < 0.02, f"Volume: expected ≈{expected_vol}, got {vol}"
    
        solid = result.val()
        assert solid.isInside((0, 0, height / 2.0), tolerance=1e-6) is False, (
            "Expected central axis point to be in the hole (not solid)"
        )
        assert solid.isInside((inner_r + 1.0, 0, height / 2.0), tolerance=1e-6) is True, (
            "Expected point in ring material to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00003801/gpt_generated.stl')
