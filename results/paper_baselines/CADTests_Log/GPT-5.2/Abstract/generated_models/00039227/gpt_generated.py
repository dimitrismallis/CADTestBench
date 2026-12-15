import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        R = 20.0           # cylinder radius
        H = 30.0           # cylinder height (along +Z from midplane if centered)
        rect_w = 16.0      # rectangle cut width (X)
        rect_h = 10.0      # rectangle cut height (Y)
    
        TOL = 1e-3
    
        # --- Step 1: Create cylinder (centered at origin) ---
        # CadQuery cylinder(height, radius) is centered on the workplane origin by default.
        result = cq.Workplane("XY").cylinder(H, R)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_bb1 = (2 * R, 2 * R, H)
        expected_vol1 = math.pi * (R ** 2) * H
        print("[Step 1 - Cylinder] BoundingBox (x,y,z): "
              f"{bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f} "
              f"(expected: {expected_bb1[0]:.3f}, {expected_bb1[1]:.3f}, {expected_bb1[2]:.3f})")
        print(f"[Step 1 - Cylinder] Volume: {s1.Volume():.3f} (expected: {expected_vol1:.3f})")
        print(f"[Step 1 - Cylinder] Faces: {result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print("[Step 1 - Cylinder] " +
              ("PASS" if (abs(bb1.xlen - expected_bb1[0]) < TOL and
                         abs(bb1.ylen - expected_bb1[1]) < TOL and
                         abs(bb1.zlen - expected_bb1[2]) < TOL and
                         abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-3)
               else "MISMATCH: cylinder dimensions/volume unexpected"))
    
        # --- Step 2: Cut a centered rectangular through-slot ("empty rectangle") ---
        # Make rectangle on top face workplane and cut through all.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(rect_w, rect_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        # Since the slot stays within the cylinder's silhouette, bbox should remain unchanged.
        expected_vol2 = expected_vol1 - (rect_w * rect_h * H)
        print("[Step 2 - Rectangular thru-cut] BoundingBox (x,y,z): "
              f"{bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f} "
              f"(expected unchanged: {expected_bb1[0]:.3f}, {expected_bb1[1]:.3f}, {expected_bb1[2]:.3f})")
        print(f"[Step 2 - Rectangular thru-cut] Volume: {s2.Volume():.3f} (expected: {expected_vol2:.3f})")
        print(f"[Step 2 - Rectangular thru-cut] Faces total: {result.faces().size()} (info)")
        print(f"[Step 2 - Rectangular thru-cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print("[Step 2 - Rectangular thru-cut] " +
              ("PASS" if (abs(bb2.xlen - expected_bb1[0]) < TOL and
                         abs(bb2.ylen - expected_bb1[1]) < TOL and
                         abs(bb2.zlen - expected_bb1[2]) < TOL and
                         abs(s2.Volume() - expected_vol2) / expected_vol2 < 1e-3)
               else "MISMATCH: bbox changed unexpectedly or volume not as expected"))
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - 2 * R) < TOL, f"X size: expected {2*R}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * R) < TOL, f"Y size: expected {2*R}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z size: expected {H}, got {bb.zlen}"
    
        # Sanity: cylinder outer face should still exist
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer surface), got {cyl_faces}"
    
        # Volume check (slot fully inside cylinder for given parameters)
        expected_cyl_vol = math.pi * (R ** 2) * H
        expected_slot_vol = rect_w * rect_h * H
        expected_total_vol = expected_cyl_vol - expected_slot_vol
        actual_vol = final.Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 1e-3, (
            f"Volume: expected {expected_total_vol}, got {actual_vol}"
        )
    
        # Containment: center point should be empty now due to cut
        assert not final.isInside((0, 0, 0), tolerance=1e-6), "Center point should be void due to rectangular cut"
    
        # Containment: a point near outer radius should still be solid
        assert final.isInside((R * 0.9, 0, 0), tolerance=1e-6), "Point near outer wall should be solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00039227/gpt_generated.stl')
