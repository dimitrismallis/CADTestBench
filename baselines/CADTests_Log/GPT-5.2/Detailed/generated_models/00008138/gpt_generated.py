import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _report_state(tag: str, wp: cq.Workplane, expected_bb=None, expected_vol=None):
        """Small helper for consistent debug printing (prints only, no asserts)."""
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = shape.Volume()
        faces_n = wp.faces().size()
        cyl_faces_n = wp.faces("%Cylinder").size()
        plane_faces_n = wp.faces("%Plane").size()
    
        print(f"[{tag}] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f} "
              f"(xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f})")
        print(f"[{tag}] Volume: {vol:.12f}")
        print(f"[{tag}] Faces: total={faces_n}, %Cylinder={cyl_faces_n}, %Plane={plane_faces_n}")
    
        if expected_bb is not None:
            ex, ey, ez = expected_bb
            ok_bb = (abs(bb.xlen - ex) < 1e-6 and abs(bb.ylen - ey) < 1e-6 and abs(bb.zlen - ez) < 1e-6)
            print(f"[{tag}] Expected BB (x,y,z)=({ex:.6f},{ey:.6f},{ez:.6f}) -> "
                  f"{'PASS' if ok_bb else 'MISMATCH'}")
    
        if expected_vol is not None:
            # volume can be numerically off a bit; use relative tolerance for print only
            rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else abs(vol - expected_vol)
            ok_vol = rel_err < 1e-3
            print(f"[{tag}] Expected volume={expected_vol:.12f}, rel_err={rel_err:.6e} -> "
                  f"{'PASS' if ok_vol else 'MISMATCH'}")
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given by prompt) ---
        h = 0.75
        od = 0.07812
        id_ = 0.046741
        ro = od / 2.0
        ri = id_ / 2.0
        z_shift = h / 2.0
    
        # --- Step 1: Outer solid cylinder (height h, outer diameter od) ---
        result = cq.Workplane("XY").cylinder(h, ro)
    
        # --- Debug: Step 1 ---
        expected_outer_vol = math.pi * (ro ** 2) * h
        _report_state(
            "Step 1 - Outer cylinder",
            result,
            expected_bb=(od, od, h),
            expected_vol=expected_outer_vol
        )
    
        # --- Step 2: Cut inner cylinder (through-all) to make it hollow ---
        # Use a workplane at top face and cut a circle through all.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(ri).cutThruAll()
    
        # --- Debug: Step 2 ---
        expected_tube_vol = math.pi * (ro ** 2 - ri ** 2) * h
        _report_state(
            "Step 2 - Hollowed (tube)",
            result,
            expected_bb=(od, od, h),
            expected_vol=expected_tube_vol
        )
        print(f"[Step 2 - Hollowed (tube)] Expected cylindrical faces: 2 (OD + ID). "
              f"Actual: {result.faces('%Cylinder').size()} -> "
              f"{'PASS' if result.faces('%Cylinder').size() == 2 else 'MISMATCH'}")
    
        # --- Step 3: Translate along +Z by half height (center vertically per prompt) ---
        # This moves the cylinder so it spans z=[0, h], i.e. center at z=+h/2.
        result = result.translate((0, 0, z_shift))
    
        # --- Debug: Step 3 ---
        _report_state(
            "Step 3 - Translated +Z by h/2",
            result,
            expected_bb=(od, od, h),
            expected_vol=expected_tube_vol
        )
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Translated +Z by h/2] Expected zmin=0, zmax={h:.6f}. "
              f"Actual zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f} -> "
              f"{'PASS' if abs(bb3.zmin - 0.0) < 1e-6 and abs(bb3.zmax - h) < 1e-6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - od) < TOL, f"X size: expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"Y size: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Z size: expected {h}, got {bb.zlen}"
    
        # Vertical placement: translated by +h/2 => z range [0, h]
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"zmax: expected {h}, got {bb.zmax}"
    
        # Tube volume check
        expected_vol = math.pi * (ro ** 2 - ri ** 2) * h
        actual_vol = solid.Volume()
        # OCCT tolerances: use tight-ish rel tol but not absurd
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel_err={rel_err})"
    
        # Face-type checks: a simple tube should have 2 planar faces (top+bottom) and 2 cylindrical faces (OD+ID)
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD+ID), got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces: expected 2 (top+bottom annuli), got {plane_faces}"
    
        # Center of mass should be on axis and at z=h/2 after translation
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-9 and abs(com.y) < 1e-9, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - (h / 2.0)) < 1e-6, f"COM Z: expected {h/2.0}, got {com.z}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00008138/gpt_generated.stl')
