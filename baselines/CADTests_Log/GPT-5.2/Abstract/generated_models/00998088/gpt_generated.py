import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 120.0   # plate length (X)
        W = 40.0    # plate width  (Y)
        T = 4.0     # plate thickness (Z)
    
        sq = 14.0   # cutout nominal square size
        r = 2.0     # corner radius for cutout profile
        inset = 3.0 # distance from outer edges to cutout outer boundary
    
        # Derived placement (two corners along the same long edge, chosen +Y edge)
        x_pos = (L / 2.0) - inset - (sq / 2.0)
        y_pos = (W / 2.0) - inset - (sq / 2.0)
    
        # --- Step 1: Base plate from rectangle sketch, extruded ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        exp_vol1 = L * W * T
        print("[Step 1 - Base plate] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base plate] Volume: {solid1.Volume():.2f} (expected {exp_vol1:.2f})")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Base plate] " +
              ("PASS" if (abs(bb1.xlen-L) < 1e-3 and abs(bb1.ylen-W) < 1e-3 and abs(bb1.zlen-T) < 1e-3) else "MISMATCH: dimensions"))
    
        # --- Step 2: Create a rounded-square cutout sketch (Sketch API) ---
        rounded_sq = (
            cq.Sketch()
            .rect(sq, sq)
            .vertices()
            .fillet(r)
        )
    
        # Place two cutout sketches on top face and cut down through thickness
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([( x_pos, y_pos), (-x_pos, y_pos)])
            .placeSketch(rounded_sq)
            .cutBlind(-T)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
    
        # expected cutout area: square with filleted corners
        cut_area = (sq * sq) - (4.0 * r * r) + (math.pi * r * r)
        exp_vol2 = exp_vol1 - 2.0 * cut_area * T
    
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Cutouts] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected unchanged {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Cutouts] Volume: {solid2.Volume():.2f} (expected ~{exp_vol2:.2f})")
        print(f"[Step 2 - Cutouts] Total faces: {result.faces().size()} (expected > 6)")
        print(f"[Step 2 - Cutouts] Cylindrical faces: {cyl_faces} (expected >= 8 from 2 cutouts * 4 rounded corners)")
        print("[Step 2 - Cutouts] " +
              ("PASS" if (abs(bb2.xlen-L) < 1e-3 and abs(bb2.ylen-W) < 1e-3 and abs(bb2.zlen-T) < 1e-3 and cyl_faces >= 8)
               else "MISMATCH: bbox or missing rounded-corner cylinders"))
    
        # --- Final object verification ---
        TOL = 1e-3
        bb = result.val().BoundingBox()
    
        # Overall size unchanged
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall thickness Z: expected {T}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Rounded corners should introduce cylindrical faces (fillet surfaces)
        cyl = result.faces("%Cylinder").size()
        assert cyl >= 8, f"Cylindrical faces: expected at least 8 (2 cutouts x 4), got {cyl}"
    
        # Volume check (allow tolerance for OCCT differences)
        actual_vol = result.val().Volume()
        expected_vol = exp_vol2
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.05, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Top and bottom faces exist
        assert result.faces(">Z").size() >= 1, f"Top faces at >Z: expected >=1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() >= 1, f"Bottom faces at <Z: expected >=1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998088/gpt_generated.stl')
