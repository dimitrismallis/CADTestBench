import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    def create_cad() -> cq.Workplane:
        # Units are "as given" (CadQuery default is mm, but we treat the numbers as generic units)
        L = 0.75  # X length
        W = 0.50  # Y width
        H = 0.75  # Z height
    
        cut_L = 0.25  # X length of cut rectangle
        cut_H = 0.50  # "height" given in prompt; interpreted as Y span here (matches width)
        cut_depth = 0.25  # negative extrude depth (down from top face)
    
        TOL = 1e-6
    
        # --- Step 1: Base block 0.75 x 0.5 x 0.75 ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1, (x1, y1, z1) = _bb_info(s1)
        vol1 = s1.Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Base block]")
        print(f"  BoundingBox (x,y,z) = ({x1:.5f}, {y1:.5f}, {z1:.5f}) expected=({L:.5f}, {W:.5f}, {H:.5f})")
        print(f"  Volume = {vol1:.8f} expected={exp_vol1:.8f}")
        print(f"  Faces total = {result.faces().size()} expected=6")
        print("  " + ("PASS" if (abs(x1-L) < 1e-7 and abs(y1-W) < 1e-7 and abs(z1-H) < 1e-7 and abs(vol1-exp_vol1) < 1e-7)
                      else "MISMATCH: base dimensions/volume"))
    
        # --- Step 2: Cutout rectangle on top face, aligned to top edge, cut down 0.25 ---
        # We want the cut rectangle to be centered in X and Y, but aligned with the top edge in Z.
        # On the top face workplane, draw a rectangle of size (cut_L in X) by (cut_H in Y=0.5),
        # then cutBlind(-cut_depth) to cut downward into the solid.
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(cut_L, cut_H)
            .cutBlind(-cut_depth)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2, (x2, y2, z2) = _bb_info(s2)
        vol2 = s2.Volume()
        exp_cut_vol = cut_L * cut_H * cut_depth
        exp_vol2 = exp_vol1 - exp_cut_vol
        print("[Step 2 - Cutout]")
        print(f"  BoundingBox (x,y,z) = ({x2:.5f}, {y2:.5f}, {z2:.5f}) expected unchanged=({L:.5f}, {W:.5f}, {H:.5f})")
        print(f"  Volume = {vol2:.8f} expected={exp_vol2:.8f} (base - cutout {exp_cut_vol:.8f})")
        print(f"  Faces total = {result.faces().size()} (expect > 6 due to notch)")
        print(f"  Planar faces = {result.faces('%Plane').size()} (should equal total faces for prismatic model)")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} expected=0")
        print("  " + ("PASS" if (abs(x2-L) < 1e-7 and abs(y2-W) < 1e-7 and abs(z2-H) < 1e-7 and abs(vol2-exp_vol2) < 1e-6)
                      else "MISMATCH: cutout seems wrong (dims/volume)"))
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb, (xf, yf, zf) = _bb_info(solid)
        volf = solid.Volume()
    
        # Overall dimensions unchanged
        assert abs(xf - L) < 1e-7, f"Overall X length: expected {L}, got {xf}"
        assert abs(yf - W) < 1e-7, f"Overall Y width: expected {W}, got {yf}"
        assert abs(zf - H) < 1e-7, f"Overall Z height: expected {H}, got {zf}"
    
        # Volume matches base minus rectangular cutout
        expected_final_vol = exp_vol1 - (cut_L * cut_H * cut_depth)
        assert abs(volf - expected_final_vol) < 1e-6, f"Volume: expected {expected_final_vol}, got {volf}"
    
        # No cylinders expected
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Sanity: all faces should be planar
        total_faces = final.faces().size()
        plane_faces = final.faces("%Plane").size()
        assert plane_faces == total_faces, f"Planar faces: expected {total_faces}, got {plane_faces}"
    
        # Check that the notch is open on the top face:
        # The top face should still exist and be planar
        assert final.faces(">Z").size() >= 1, f"Top faces: expected at least 1 planar face at >Z, got {final.faces('>Z').size()}"
    
        # Check that a point in the cutout volume is NOT inside the solid:
        # Pick point near center X=0, Y=0, Z near top but within cut depth.
        test_pt_in_cut = (0.0, 0.0, (H/2) - (cut_depth/2))  # within the removed pocket
        inside = solid.isInside(test_pt_in_cut, tolerance=1e-8)
        assert inside is False, f"Cutout containment: expected point {test_pt_in_cut} to be outside (in void), but isInside returned {inside}"
    
        # Check that a point on the side wall region is inside (material remains):
        test_pt_in_material = ((L/2) - 0.05, 0.0, (H/2) - (cut_depth/2))
        inside2 = solid.isInside(test_pt_in_material, tolerance=1e-8)
        assert inside2 is True, f"Material containment: expected point {test_pt_in_material} to be inside solid, but isInside returned {inside2}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00682073/gpt_generated.stl')
