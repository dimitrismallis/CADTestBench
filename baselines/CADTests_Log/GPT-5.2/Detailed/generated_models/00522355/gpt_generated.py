import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (unitless) ---
        H = 0.75
        OD = 0.533654
        t = 0.017308
        ID = OD - 2 * t
    
        tiny_d = 0.090144
        tiny_depth = 0.034616
    
        ro = OD / 2.0
        ri = ID / 2.0
        tiny_r = tiny_d / 2.0
    
        # The tiny blind cut can only remove material where material exists (the cap thickness = t)
        effective_hole_depth_in_material = min(t, tiny_depth)
    
        TOL = 1e-4
    
        # --- Step 1: Hollow cylinder (annulus) extruded along +Z, bottom at Z=0 ---
        result = (
            cq.Workplane("XY")
            .circle(ro)
            .circle(ri)
            .extrude(H)
        )
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (ro**2 - ri**2) * H
        print("[Step 1 - Hollow outer cylinder] BoundingBox:",
              f"x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} (expected {OD:.6f},{OD:.6f},{H:.6f})")
        print("[Step 1 - Hollow outer cylinder] zmin/zmax:",
              f"{bb1.zmin:.6f} / {bb1.zmax:.6f} (expected 0.000000 / {H:.6f})")
        print("[Step 1 - Hollow outer cylinder] Volume:",
              f"{s1.Volume():.9f} (expected {expected_vol1:.9f})")
        print("[Step 1 - Hollow outer cylinder] Faces:",
              f"{result.faces().size()} (expect 4)")
        print("[Step 1 - Hollow outer cylinder] Cylindrical faces:",
              f"{result.faces('%Cylinder').size()} (expected 2)")
        ok1 = (
            abs(bb1.xlen - OD) < TOL and abs(bb1.ylen - OD) < TOL and abs(bb1.zlen - H) < TOL and
            abs(bb1.zmin - 0.0) < 1e-6 and abs(bb1.zmax - H) < 1e-6 and
            abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-6 and
            result.faces("%Cylinder").size() == 2
        )
        print("[Step 1 - Hollow outer cylinder] " + ("PASS" if ok1 else "MISMATCH"))
    
        # --- Step 2: Bottom closing disk (cap) of thickness = wall thickness ---
        cap = cq.Workplane("XY").circle(ri).extrude(t)
        result = result.union(cap)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_cap_vol = math.pi * (ri**2) * t
        expected_vol2 = expected_vol1 + expected_cap_vol
        print("[Step 2 - Bottom cap added] BoundingBox:",
              f"x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected z={H:.6f})")
        print("[Step 2 - Bottom cap added] Volume:",
              f"{s2.Volume():.9f} (expected {expected_vol2:.9f})")
        print("[Step 2 - Bottom cap added] Faces:", f"{result.faces().size()} (informational)")
        print("[Step 2 - Bottom cap added] Cylindrical faces:",
              f"{result.faces('%Cylinder').size()} (expected 2)")
        ok2 = (
            abs(bb2.zlen - H) < TOL and
            abs(s2.Volume() - expected_vol2) / expected_vol2 < 1e-6 and
            result.faces("%Cylinder").size() == 2
        )
        print("[Step 2 - Bottom cap added] " + ("PASS" if ok2 else "MISMATCH"))
    
        # --- Step 3: Tiny hollow circle (blind cut) in the middle of bottom cap ---
        vol_before_cut = result.val().Volume()
    
        tool = cq.Workplane("XY").circle(tiny_r).extrude(tiny_depth)
        result = result.cut(tool)
    
        vol_after_cut = result.val().Volume()
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
    
        expected_removed = math.pi * (tiny_r**2) * effective_hole_depth_in_material
        expected_vol3 = expected_vol2 - expected_removed
        actual_removed = vol_before_cut - vol_after_cut
    
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 3 - Tiny bottom blind hole] BoundingBox:",
              f"x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f} (expected z={H:.6f})")
        print("[Step 3 - Tiny bottom blind hole] Volume after cut:",
              f"{vol_after_cut:.9f} (expected {expected_vol3:.9f})")
        print("[Step 3 - Tiny bottom blind hole] Volume removed:",
              f"{actual_removed:.9f} (expected {expected_removed:.9f}, effective depth in material={effective_hole_depth_in_material:.6f})")
        print("[Step 3 - Tiny bottom blind hole] Cylindrical faces:",
              f"{cyl_faces} (expected >=3)")
    
        # A line through center is entirely in void (hole+inner void), so it may hit 0 faces.
        faces_hit = s3.facesIntersectedByLine((0, 0, 0.001), (0, 0, 1))
        print("[Step 3 - Tiny bottom blind hole] facesIntersectedByLine through center (count):",
              f"{len(faces_hit)} (informational; can be 0 because line is in void)")
    
        ok3 = (
            abs(bb3.zlen - H) < TOL and
            abs(vol_after_cut - expected_vol3) / expected_vol3 < 1e-3 and
            abs(actual_removed - expected_removed) / expected_removed < 1e-2 and
            cyl_faces >= 3
        )
        print("[Step 3 - Tiny bottom blind hole] " + ("PASS" if ok3 else "MISMATCH"))
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - OD) < TOL, f"Overall X length: expected {OD}, got {bb.xlen}"
        assert abs(bb.ylen - OD) < TOL, f"Overall Y length: expected {OD}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z length: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < 1e-6, f"Z max: expected {H}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer wall, inner wall, tiny hole wall (minimum)
        cyl_cnt = result.faces("%Cylinder").size()
        assert cyl_cnt >= 3, f"Cylindrical faces: expected at least 3, got {cyl_cnt}"
    
        # Volume check (use effective hole depth into material)
        expected_total_vol = (math.pi * (ro**2 - ri**2) * H) + (math.pi * (ri**2) * t) - (math.pi * (tiny_r**2) * effective_hole_depth_in_material)
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.01, f"Volume: expected {expected_total_vol}, got {actual_vol}, rel_err={rel_err:.4f}"
    
        # Hollow region check (point within the inner void above cap thickness)
        probe_point = (ri * 0.5, 0, t + 0.01)
        assert not final.isInside(probe_point, tolerance=1e-6), f"Expected point {probe_point} to be in hollow region (not inside solid)"
    
        # Wall material check
        wall_point = ((ri + (ro - ri) * 0.5), 0, H * 0.5)
        assert final.isInside(wall_point, tolerance=1e-6), f"Expected point {wall_point} to be inside the cylinder wall"
    
        # Blind hole check: point inside tiny hole volume in cap should NOT be inside solid
        hole_void_point = (0, 0, min(effective_hole_depth_in_material, 0.5 * t))
        assert not final.isInside(hole_void_point, tolerance=1e-6), f"Expected point {hole_void_point} to be inside the tiny hole void"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00522355/gpt_generated.stl')
