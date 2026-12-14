import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(wp: cq.Workplane):
        s = wp.val()
        bb = s.BoundingBox()
        return bb, s
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        D1 = 0.059646
        R1 = D1 / 2.0
        H1 = 0.750036
    
        D2 = D1 / 2.0
        R2 = D2 / 2.0
        H2 = H1 * 5.0  # 3.75018
    
        TOL = 1e-6
    
        # --- Step 1: Large cylinder (diameter D1, height H1), base on XY at z=0 ---
        # cylinder primitive is centered by default; use centered=(True,True,False) so it starts at z=0 and goes up.
        large = cq.Workplane("XY").cylinder(H1, R1, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb1, s1 = _bb_info(large)
        expected_vol1 = math.pi * (R1**2) * H1
        print("[Step 1 - Large cylinder]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb1.xlen:.9f}, {bb1.ylen:.9f}, {bb1.zlen:.9f}) expected=({D1:.9f}, {D1:.9f}, {H1:.9f})")
        print(f"  BoundingBox zmin={bb1.zmin:.9f} expected=0.000000000")
        print(f"  Volume={s1.Volume():.12f} expected={expected_vol1:.12f}")
        print(f"  Faces={large.faces().size()} (expected 3 for a simple cylinder)")
        print(f"  Cylindrical faces={large.faces('%Cylinder').size()} (expected 1)")
        ok_step1 = (abs(bb1.xlen - D1) < 1e-5 and abs(bb1.zlen - H1) < 1e-5 and abs(bb1.zmin - 0.0) < 1e-5)
        print(f"  {'PASS' if ok_step1 else 'MISMATCH: large cylinder dimensions/placement'}")
    
        # --- Step 2: Small long cylinder (diameter D2, height H2) attached to bottom of large ---
        # Place it so its top is at z=0 and it extends down to z=-H2.
        small = (
            cq.Workplane("XY")
            .cylinder(H2, R2, centered=(True, True, False))  # base at z=0, top at z=H2
            .translate((0, 0, -H2))  # base at z=-H2, top at z=0
        )
    
        # --- Debug: Step 2 ---
        bb2, s2 = _bb_info(small)
        expected_vol2 = math.pi * (R2**2) * H2
        print("[Step 2 - Small long cylinder]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.9f}, {bb2.ylen:.9f}, {bb2.zlen:.9f}) expected=({D2:.9f}, {D2:.9f}, {H2:.9f})")
        print(f"  BoundingBox zmax={bb2.zmax:.9f} expected=0.000000000")
        print(f"  BoundingBox zmin={bb2.zmin:.9f} expected={-H2:.9f}")
        print(f"  Volume={s2.Volume():.12f} expected={expected_vol2:.12f}")
        print(f"  Faces={small.faces().size()} (expected 3 for a simple cylinder)")
        print(f"  Cylindrical faces={small.faces('%Cylinder').size()} (expected 1)")
        ok_step2 = (abs(bb2.xlen - D2) < 1e-5 and abs(bb2.zlen - H2) < 1e-5 and abs(bb2.zmax - 0.0) < 1e-5)
        print(f"  {'PASS' if ok_step2 else 'MISMATCH: small cylinder dimensions/placement'}")
    
        # --- Step 3: Union cylinders into final stepped shaft ---
        result = large.union(small)
    
        # --- Debug: Step 3 ---
        bb3, s3 = _bb_info(result)
        expected_zmin = -H2
        expected_zmax = H1
        expected_total_h = H1 + H2
        expected_total_vol = expected_vol1 + expected_vol2  # should be exact: only touch at z=0 (no overlap volume)
        print("[Step 3 - Union result]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb3.xlen:.9f}, {bb3.ylen:.9f}, {bb3.zlen:.9f}) expected=({D1:.9f}, {D1:.9f}, {expected_total_h:.9f})")
        print(f"  BoundingBox zmin={bb3.zmin:.9f} expected={expected_zmin:.9f}")
        print(f"  BoundingBox zmax={bb3.zmax:.9f} expected={expected_zmax:.9f}")
        print(f"  Volume={s3.Volume():.12f} expected≈{expected_total_vol:.12f}")
        print(f"  Faces={result.faces().size()} (expect 5: 2 cylindrical + 3 planar, since the interface becomes an outer annular planar face)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} (expected 2)")
        ok_step3 = (
            abs(bb3.xlen - D1) < 1e-5 and
            abs(bb3.zmin - expected_zmin) < 1e-5 and
            abs(bb3.zmax - expected_zmax) < 1e-5
        )
        print(f"  {'PASS' if ok_step3 else 'MISMATCH: union overall dimensions/placement'}")
    
        # --- Final object verification ---
        bb = s3.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - D1) < 1e-5, f"Overall max diameter (xlen): expected {D1}, got {bb.xlen}"
        assert abs(bb.ylen - D1) < 1e-5, f"Overall max diameter (ylen): expected {D1}, got {bb.ylen}"
        assert abs(bb.zmin - (-H2)) < 1e-5, f"Overall zmin: expected {-H2}, got {bb.zmin}"
        assert abs(bb.zmax - (H1)) < 1e-5, f"Overall zmax: expected {H1}, got {bb.zmax}"
        assert abs(bb.zlen - (H1 + H2)) < 1e-5, f"Overall height (zlen): expected {H1+H2}, got {bb.zlen}"
    
        # Topology sanity
        assert result.solids().size() == 1, f"Expected 1 solid after union, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 2, f"Expected 2 cylindrical faces (two diameters), got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() >= 3, f"Expected at least 3 planar faces (top, bottom, and shoulder/interface), got {result.faces('%Plane').size()}"
    
        # Volume check (allow small kernel tolerance)
        vol = s3.Volume()
        expected_vol = expected_total_vol
        rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 1e-4, f"Volume mismatch: expected {expected_vol}, got {vol}, rel_err={rel_err}"
    
        # Centering check (coaxial on Z, centered at x=y=0)
        c = s3.Center()
        assert abs(c.x) < 1e-7 and abs(c.y) < 1e-7, f"Expected center x=y=0 (coaxial), got center=({c.x},{c.y},{c.z})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00521217/gpt_generated.stl')
