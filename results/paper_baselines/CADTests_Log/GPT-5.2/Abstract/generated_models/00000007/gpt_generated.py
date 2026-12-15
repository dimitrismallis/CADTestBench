import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        r = 10.0          # circle radius (mm)
        h = 20.0          # extrusion height (mm)
        TOL = 1e-2
    
        # --- Step 1: Create 2D circle sketch (pending wire) on XY plane ---
        wp = cq.Workplane("XY").circle(r)
    
        # --- Debug: Step 1 ---
        print("[Step 1 - 2D circle] Workplane stack size:", wp.size(), "(expected: >=1 pending wire)")
        # At this point, there's typically not a solid yet; avoid solid/volume assumptions.
        print("[Step 1 - 2D circle] Solids on stack:", wp.solids().size(), "(expected: 0)")
        # Faces may be 0 before extrusion; report anyway for visibility.
        print("[Step 1 - 2D circle] Faces selected (%Plane):", wp.faces("%Plane").size(), "(expected: 0 before extrusion)")
        print("[Step 1 - 2D circle] PASS" if wp.solids().size() == 0 else "[Step 1 - 2D circle] MISMATCH: unexpected solid exists")
    
        # --- Step 2: Extrude the circle to create a cylinder ---
        result = wp.extrude(h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_x = 2 * r
        expected_y = 2 * r
        expected_z = h
        expected_vol = math.pi * (r ** 2) * h
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 2 - Extrude] Expected BB:  x={expected_x:.3f}, y={expected_y:.3f}, z={expected_z:.3f}")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.3f}, expected: {expected_vol:.3f}")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 2)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        ok_dims = (abs(bb.xlen - expected_x) < TOL and abs(bb.ylen - expected_y) < TOL and abs(bb.zlen - expected_z) < TOL)
        print("[Step 2 - Extrude] PASS" if ok_dims else "[Step 2 - Extrude] MISMATCH: dimensions off")
    
        # --- Final object verification ---
        # Basic: exactly one solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - (2 * r)) < TOL, f"X size: expected {2*r}, got {bb.xlen}"
        assert abs(bb.ylen - (2 * r)) < TOL, f"Y size: expected {2*r}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Z size: expected {h}, got {bb.zlen}"
    
        # Face type counts for a simple cylinder
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
    
        # Volume check
        expected_vol = math.pi * (r ** 2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Centering checks: should be centered in X/Y; Z should run from 0 to h by default extrude
        # CadQuery extrude() from the sketch typically extrudes in +Z from the sketch plane at z=0.
        assert abs(bb.xmin + r) < TOL and abs(bb.xmax - r) < TOL, f"X extents: expected [-{r}, {r}], got [{bb.xmin}, {bb.xmax}]"
        assert abs(bb.ymin + r) < TOL and abs(bb.ymax - r) < TOL, f"Y extents: expected [-{r}, {r}], got [{bb.ymin}, {bb.ymax}]"
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - h) < TOL, f"Z extents: expected [0, {h}], got [{bb.zmin}, {bb.zmax}]"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00000007/gpt_generated.stl')
