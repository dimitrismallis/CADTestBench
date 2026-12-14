import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 80.0   # base length (X)
        H = 40.0   # base height (Y)
        T = 4.0    # slight extrusion thickness (Z)
    
        cut_L = 24.0  # cutout length (X)
        cut_H = 12.0  # cutout height (Y)
    
        # Positioning: midpoint of length => x=0
        # "slightly above the midpoint of its height" => y = +H*0.10 (10% of height)
        cut_y_offset = H * 0.10
    
        # --- Step 1: Base rectangle extruded slightly ---
        result = cq.Workplane("XY").rect(L, H).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * H * T
        print("[Step 1 - Base extrude] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected {L:.2f}, {H:.2f}, {T:.2f})")
        print(f"[Step 1 - Base extrude] Volume: {s1.Volume():.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Base extrude] Faces: {result.faces().size()} (expected 6)")
        ok1 = (abs(bb1.xlen - L) < 1e-3 and abs(bb1.ylen - H) < 1e-3 and abs(bb1.zlen - T) < 1e-3)
        print(f"[Step 1 - Base extrude] {'PASS' if ok1 else 'MISMATCH: base dimensions incorrect'}")
    
        # --- Step 2: Rectangular cut-out (mid X, slightly above mid Y), cut thru all ---
        # Workplane on top face; center the rectangle at (0, cut_y_offset)
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, cut_y_offset)
            .rect(cut_L, cut_H)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_cut_vol = cut_L * cut_H * T
        expected_vol2 = expected_vol1 - expected_cut_vol
        print("[Step 2 - Cut-out] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected unchanged {L:.2f}, {H:.2f}, {T:.2f})")
        print(f"[Step 2 - Cut-out] Volume: {s2.Volume():.2f} (expected {expected_vol2:.2f})")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Cut-out] Cylindrical faces: {cyl_faces} (expected 0 for rectangular cut)")
        # Check that a point in the middle of the cut region is NOT inside, while a point away from cut IS inside.
        inside_far = s2.isInside((0, -H*0.40, T*0.5), tolerance=1e-6)
        inside_cut = s2.isInside((0, cut_y_offset, T*0.5), tolerance=1e-6)
        print(f"[Step 2 - Cut-out] isInside far-from-cut point: {inside_far} (expected True)")
        print(f"[Step 2 - Cut-out] isInside cut-center point: {inside_cut} (expected False)")
        ok2 = (
            abs(bb2.xlen - L) < 1e-3 and abs(bb2.ylen - H) < 1e-3 and abs(bb2.zlen - T) < 1e-3
            and inside_far is True and inside_cut is False
        )
        print(f"[Step 2 - Cut-out] {'PASS' if ok2 else 'MISMATCH: cut-out may be misplaced or not cutting'}")
    
        # --- Final object verification ---
        TOL = 1e-3
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall dimensions unchanged by internal cut
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Ensure exactly one solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check (rectangular through-cut)
        expected_vol = (L * H * T) - (cut_L * cut_H * T)
        actual_vol = s.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # No cylindrical faces expected for purely prismatic geometry
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Cut placement verification via point containment
        # Point in cut region should be outside; point elsewhere should be inside.
        assert s.isInside((0, cut_y_offset, T * 0.5), tolerance=1e-6) is False, (
            "Cut-out center point expected to be outside (void), but is inside"
        )
        assert s.isInside((0, -H * 0.40, T * 0.5), tolerance=1e-6) is True, (
            "Point away from cut expected to be inside solid, but is outside"
        )
    
        # Sanity: cut is slightly above mid-height (positive Y)
        assert cut_y_offset > 0, f"cut_y_offset should be > 0 (above midpoint), got {cut_y_offset}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00002298/gpt_generated.stl')
