import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units: CadQuery default is mm. Prompt uses meters, so convert to mm.
        m_to_mm = 1000.0
    
        outer_len = 0.06 * m_to_mm      # 60 mm
        outer_wid = 0.06 * m_to_mm      # 60 mm
        height    = 0.75 * m_to_mm      # 750 mm
        pad       = 0.0045 * m_to_mm    # 4.5 mm (wall thickness on each side)
    
        inner_len = outer_len - 2 * pad
        inner_wid = outer_wid - 2 * pad
    
        # --- Step 1: Outer rectangular prism (pipe exterior) ---
        result = cq.Workplane("XY").box(outer_len, outer_wid, height, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = outer_len * outer_wid * height
        print(f"[Step 1 - Outer solid] BoundingBox (mm): x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - Outer solid] Expected dims (mm): x={outer_len:.3f}, y={outer_wid:.3f}, z={height:.3f}")
        print(f"[Step 1 - Outer solid] Volume (mm^3): {vol1:.3f}, expected: {expected_vol1:.3f}")
        print(f"[Step 1 - Outer solid] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Outer solid] "
              f"{'PASS' if abs(bb1.xlen-outer_len)<1e-6 and abs(bb1.ylen-outer_wid)<1e-6 and abs(bb1.zlen-height)<1e-6 else 'MISMATCH: outer dimensions'}")
    
        # --- Step 2: Cut inner void (through all) with padding on all sides ---
        # Make an inner box slightly taller to guarantee clean cut through the full height.
        cut_height = height + 2.0  # 2 mm extra total
        inner_cut = cq.Workplane("XY").box(inner_len, inner_wid, cut_height, centered=True)
        result = result.cut(inner_cut)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (outer_len * outer_wid * height) - (inner_len * inner_wid * height)
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        print(f"[Step 2 - Inner cut] BoundingBox (mm): x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Inner cut] Expected overall dims unchanged (mm): x={outer_len:.3f}, y={outer_wid:.3f}, z={height:.3f}")
        print(f"[Step 2 - Inner cut] Volume (mm^3): {vol2:.3f}, expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Inner cut] Faces: total={total_faces}, planar={plane_faces}, cylindrical={cyl_faces} (expected cylindrical=0)")
        print(f"[Step 2 - Inner cut] "
              f"{'PASS' if abs(bb2.xlen-outer_len)<1e-6 and abs(bb2.ylen-outer_wid)<1e-6 and abs(bb2.zlen-height)<1e-6 else 'MISMATCH: overall dimensions changed'}")
    
        # --- Final object verification ---
        TOL = 1e-3  # 0.001 mm tolerance (very strict, but operations are exact for boxes)
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - outer_len) < TOL, f"Overall X length: expected {outer_len} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - outer_wid) < TOL, f"Overall Y width: expected {outer_wid} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height} mm, got {bb.zlen} mm"
    
        # Sanity: single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Should be a rectangular tube: planar faces only
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Non-planar faces present: planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Check void dimensions indirectly:
        # The model is centered at origin; points inside the hollow should be outside the solid.
        # Center point should be in the void (NOT inside solid).
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), "Center point expected to be hollow (not inside solid) but isInside returned True"
    
        # Points within the wall should be inside the solid.
        # Take a point on +X wall mid-thickness: x = inner_len/2 + pad/2, y=0, z=0
        wall_test_pt = (inner_len / 2.0 + pad / 2.0, 0.0, 0.0)
        assert solid.isInside(wall_test_pt, tolerance=1e-6), (
            f"Wall test point expected inside solid but isInside returned False. point={wall_test_pt}"
        )
    
        # Point just inside the hollow near +X inner surface should be NOT inside the solid.
        void_test_pt = (inner_len / 2.0 - 0.1, 0.0, 0.0)  # 0.1 mm inside the void
        assert not solid.isInside(void_test_pt, tolerance=1e-6), (
            f"Void test point expected outside solid but isInside returned True. point={void_test_pt}"
        )
    
        # Volume check (outer minus inner prism)
        expected_vol = (outer_len * outer_wid * height) - (inner_len * inner_wid * height)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 1e-6, f"Volume: expected {expected_vol} mm^3, got {actual_vol} mm^3 (rel err {rel_err})"
    
        # Center of mass should be at origin due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass expected near (0,0,0), got ({com.x},{com.y},{com.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670259/gpt_generated.stl')
