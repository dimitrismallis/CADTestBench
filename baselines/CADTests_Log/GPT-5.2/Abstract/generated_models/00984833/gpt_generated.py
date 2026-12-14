import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 80.0          # length (X) for both tiers
        W1 = 50.0         # base width (Y)
        W2 = 44.0         # top width (Y) - slightly smaller, same length
        H = 10.0          # extrude height for each tier
    
        TOL = 1e-2
    
        # --- Step 1: Base rectangle sketch + extrude ---
        result = cq.Workplane("XY").rect(L, W1).extrude(H)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol_1 = L * W1 * H
        print("[Step 1 - Base extrude]")
        print(f"  BoundingBox (x,y,z): {bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected: {L:.2f}, {W1:.2f}, {H:.2f})")
        print(f"  Volume: {s1.Volume():.2f} (expected: {expected_vol_1:.2f})")
        print(f"  Faces: {result.faces().size()} (expected: 6 for a rectangular prism)")
        print("  " + ("PASS" if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W1) < TOL and abs(bb1.zlen - H) < TOL) else "MISMATCH: base dimensions wrong"))
    
        # --- Step 2: Top rectangle (same length, smaller width) on top face + extrude same height ---
        # Centered automatically because we sketch on a centered workplane on the top face.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").rect(L, W2).extrude(H)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol_2 = expected_vol_1 + (L * W2 * H)
        print("[Step 2 - Top tier extrude]")
        print(f"  BoundingBox (x,y,z): {bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected: {L:.2f}, {W1:.2f}, {2*H:.2f})")
        print(f"  Volume: {s2.Volume():.2f} (expected: {expected_vol_2:.2f})")
        print(f"  Faces: {result.faces().size()} (expected: 10 for a 2-tier step block)")
        # Explanation of expected face count:
        # - bottom face: 1
        # - top face: 1
        # - outer side faces of base (4) + outer side faces of top tier (4) = 8
        # Total = 10
        print("  " + ("PASS" if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W1) < TOL and abs(bb2.zlen - (2*H)) < TOL) else "MISMATCH: overall dimensions wrong"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W1) < TOL, f"Overall Y width: expected {W1}, got {bb.ylen}"
        assert abs(bb.zlen - (2 * H)) < TOL, f"Overall Z height: expected {2*H}, got {bb.zlen}"
    
        # Centering about origin in X and Y (should be symmetric)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected ~0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBoundBox Y: expected ~0, got {cbb.y}"
        assert abs(cbb.z - H) < TOL, f"CenterOfBoundBox Z: expected ~{H}, got {cbb.z}"
    
        # Volume check: sum of two prisms (they touch at a face; no overlap volume)
        expected_vol = (L * W1 * H) + (L * W2 * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Face sanity checks
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"All faces should be planar for this model; planar={result.faces('%Plane').size()}, total={result.faces().size()}"
        )
        assert result.faces().size() == 10, f"Face count: expected 10 for a 2-tier step, got {result.faces().size()}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00984833/gpt_generated.stl')
