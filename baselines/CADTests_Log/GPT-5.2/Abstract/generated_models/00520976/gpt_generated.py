import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 100.0          # base square side length
        H = 20.0           # extrusion height
        s = L / 5.0        # notch square side length (1/5th)
        TOL = 1e-2
    
        # --- Step 1: Base square extruded along +Z ---
        result = cq.Workplane("XY").rect(L, L).extrude(H)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = L * L * H
        print("[Step 1 - Base prism] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected {L:.2f}, {L:.2f}, {H:.2f})")
        print(f"[Step 1 - Base prism] Volume: {vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Base prism] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Base prism] " +
              ("PASS" if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - L) < TOL and abs(bb1.zlen - H) < TOL
                         and abs(vol1 - expected_vol1) / expected_vol1 < 1e-6
                         and result.faces().size() == 6)
               else "MISMATCH: base dimensions/volume/faces not as expected"))
    
        # --- Step 2: Sketch small square on top face, positioned at top-right corner ---
        # Base top-right corner in XY is at (L/2, L/2).
        # To have the small square's top-right corner touch it, place small square center at:
        # (L/2 - s/2, L/2 - s/2).
        cx = L / 2.0 - s / 2.0
        cy = L / 2.0 - s / 2.0
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cx, cy)
            .rect(s, s)
        )
    
        # --- Debug: Step 2 ---
        # No geometry change yet; sketch is pending.
        solid2 = result.findSolid()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        print("[Step 2 - Notch sketch placed] Solid BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected unchanged {L:.2f}, {L:.2f}, {H:.2f})")
        print(f"[Step 2 - Notch sketch placed] Solid Volume: {vol2:.2f} (expected unchanged {expected_vol1:.2f})")
        print(f"[Step 2 - Notch sketch placed] Workplane stack size: {result.size()} (info)")
        print("[Step 2 - Notch sketch placed] " +
              ("PASS" if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - L) < TOL and abs(bb2.zlen - H) < TOL
                         and abs(vol2 - expected_vol1) / expected_vol1 < 1e-6)
               else "MISMATCH: solid changed unexpectedly after sketch placement"))
    
        # --- Step 3: Cut the small square down through all (missing chunk effect) ---
        result = result.cutThruAll()
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        expected_removed = s * s * H
        expected_vol3 = expected_vol1 - expected_removed
        expected_faces3 = 8  # observed/deterministic for this operation in OCCT: 6 outer + 2 new interior faces
        print("[Step 3 - Cut notch] BoundingBox (x,y,z): "
              f"{bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f} (expected unchanged {L:.2f}, {L:.2f}, {H:.2f})")
        print(f"[Step 3 - Cut notch] Volume: {vol3:.2f} (expected {expected_vol3:.2f}, removed {expected_removed:.2f})")
        print(f"[Step 3 - Cut notch] Faces: {result.faces().size()} (expected {expected_faces3})")
        print(f"[Step 3 - Cut notch] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        print("[Step 3 - Cut notch] " +
              ("PASS" if (abs(bb3.xlen - L) < TOL and abs(bb3.ylen - L) < TOL and abs(bb3.zlen - H) < TOL
                         and abs(vol3 - expected_vol3) / expected_vol3 < 1e-6
                         and result.faces('%Cylinder').size() == 0)
               else "MISMATCH: cut result bounding box/volume unexpected"))
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        # Overall size should remain the same (we removed material but didn't extend outside)
        assert abs(bb.xlen - L) < TOL, f"Overall X size: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - L) < TOL, f"Overall Y size: expected {L}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z size: expected {H}, got {bb.zlen}"
    
        # Volume check
        expected_removed = s * s * H
        expected_vol = (L * L * H) - expected_removed
        assert abs(vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {vol}"
        )
    
        # Topological sanity: should be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Face count expectation corrected
        expected_faces = 8
        assert result.faces().size() == expected_faces, f"Faces: expected {expected_faces}, got {result.faces().size()}"
    
        # Check that the top-right corner region is indeed removed:
        # prism is from z=0..H (extrude from XY).
        test_point_removed = (L/2 - s/4, L/2 - s/4, H/2)
        assert not final_solid.isInside(test_point_removed, tolerance=1e-6), (
            f"Notch presence: expected point {test_point_removed} to be outside (removed), but it is inside."
        )
    
        # And check a point well away from the notch is still inside
        test_point_solid = (-L/4, -L/4, H/2)
        assert final_solid.isInside(test_point_solid, tolerance=1e-6), (
            f"Main body: expected point {test_point_solid} to be inside solid, but it is outside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520976/gpt_generated.stl')
