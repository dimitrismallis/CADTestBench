import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 1.0
        W = 0.1
        H = 1.25
    
        # Slight extra extrusion ("extrude this rectangle slightly")
        cap_h = 0.02  # small, explicit amount
    
        # Hole parameters
        hole_L = 0.5
        hole_W = 0.1
        hole_H = 0.075
        bottom_padding = 0.25
    
        # Final translation for visualization
        tx, ty, tz = (0.2, 0.1, 0.05)
    
        TOL = 1e-6
    
        # --- Step 1: Main rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        print("[Step 1 - Base prism]")
        print(f"  BoundingBox (x,y,z) = ({bb1.xlen:.4f}, {bb1.ylen:.4f}, {bb1.zlen:.4f}) expected ({L:.4f}, {W:.4f}, {H:.4f})")
        print(f"  zmin={bb1.zmin:.4f}, zmax={bb1.zmax:.4f} (expected {-H/2:.4f}, {H/2:.4f})")
        print(f"  Volume={solid1.Volume():.6f} expected {L*W*H:.6f}")
        print(f"  Faces={result.faces().size()} expected 6")
        ok1 = (abs(bb1.xlen - L) < 1e-4 and abs(bb1.ylen - W) < 1e-4 and abs(bb1.zlen - H) < 1e-4)
        print(f"  {'PASS' if ok1 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Add slight extrusion on top (cap) ---
        # Extrude a rectangle of the same footprint from the top face upward by cap_h
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(L, W)
            .extrude(cap_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_z = H + cap_h
        expected_vol2 = (L * W * H) + (L * W * cap_h)
        print("[Step 2 - Top cap extrusion]")
        print(f"  BoundingBox (x,y,z) = ({bb2.xlen:.4f}, {bb2.ylen:.4f}, {bb2.zlen:.4f}) expected zlen {expected_z:.4f}")
        print(f"  Volume={solid2.Volume():.6f} expected {expected_vol2:.6f}")
        print(f"  Faces={result.faces().size()} (should be >= 6)")
        ok2 = (abs(bb2.zlen - expected_z) < 1e-4 and abs(solid2.Volume() - expected_vol2) / expected_vol2 < 1e-4)
        print(f"  {'PASS' if ok2 else 'MISMATCH: cap extrusion not applied as expected'}")
    
        # --- Step 3: Cut the rectangular hole near the bottom ---
        # Base zmin after cap is still at -H/2 (cap is added on top only).
        # Hole bottom = zmin + bottom_padding
        zmin = bb2.zmin
        hole_bottom_z = zmin + bottom_padding
        hole_center_z = hole_bottom_z + hole_H / 2.0
    
        # Create a workplane at the hole center Z and cut upward/downward symmetrically by hole_H
        result = (
            result
            .workplane(offset=hole_center_z)  # offset from XY plane at z=0
            .rect(hole_L, hole_W)
            .cutBlind(hole_H)  # cuts in -Z direction by default from the workplane plane
        )
    
        # Note: cutBlind cuts "down" relative to the current workplane normal (+Z),
        # so to place the cut spanning [hole_center_z - hole_H, hole_center_z], we used plane at hole_center_z
        # and cutBlind(hole_H) which removes material below the plane.
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        expected_vol3 = expected_vol2 - (hole_L * hole_W * hole_H)
        cyl_faces = result.faces("%CYLINDER").size()
        print("[Step 3 - Rectangular hole cut]")
        print(f"  BoundingBox unchanged? (x,y,z)=({bb3.xlen:.4f},{bb3.ylen:.4f},{bb3.zlen:.4f}) expected ({bb2.xlen:.4f},{bb2.ylen:.4f},{bb2.zlen:.4f})")
        print(f"  Volume={solid3.Volume():.6f} expected {expected_vol3:.6f}")
        print(f"  Cylindrical faces count={cyl_faces} expected 0 (rectangular cut)")
        # Soft check: volume reduction close to expected
        ok3 = (abs(bb3.xlen - bb2.xlen) < 1e-6 and abs(bb3.ylen - bb2.ylen) < 1e-6 and abs(bb3.zlen - bb2.zlen) < 1e-6
               and abs(solid3.Volume() - expected_vol3) / expected_vol3 < 5e-3 and cyl_faces == 0)
        print(f"  Hole placement: zmin={bb3.zmin:.4f}, hole_bottom_z={hole_bottom_z:.4f}, hole_center_z={hole_center_z:.4f}")
        print(f"  {'PASS' if ok3 else 'MISMATCH: hole cut unexpected (dims/volume/face types)'}")
    
        # --- Step 4: Translate entire structure slightly ---
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 4 ---
        solid4 = result.val()
        bb4 = solid4.BoundingBox()
        center4 = solid4.Center()
        print("[Step 4 - Translation]")
        print(f"  BoundingBox lens (x,y,z)=({bb4.xlen:.4f},{bb4.ylen:.4f},{bb4.zlen:.4f}) expected unchanged ({bb3.xlen:.4f},{bb3.ylen:.4f},{bb3.zlen:.4f})")
        print(f"  Center after translate = ({center4.x:.4f}, {center4.y:.4f}, {center4.z:.4f}) expected approx ({tx:.4f}, {ty:.4f}, {tz + cap_h/2:.4f}) (z approx depends on removed slot)")
        ok4 = (abs(bb4.xlen - bb3.xlen) < 1e-6 and abs(bb4.ylen - bb3.ylen) < 1e-6 and abs(bb4.zlen - bb3.zlen) < 1e-6)
        print(f"  {'PASS' if ok4 else 'MISMATCH: translation changed size unexpectedly'}")
    
        # --- Final object verification ---
        final = result
        solidF = final.val()
        bbF = solidF.BoundingBox()
    
        # Overall size checks (translation should not change lengths)
        assert abs(bbF.xlen - L) < 1e-4, f"Overall X length: expected {L}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < 1e-4, f"Overall Y width: expected {W}, got {bbF.ylen}"
        assert abs(bbF.zlen - (H + cap_h)) < 1e-4, f"Overall Z height: expected {H + cap_h}, got {bbF.zlen}"
    
        # Volume check
        expected_volF = (L * W * (H + cap_h)) - (hole_L * hole_W * hole_H)
        actual_volF = solidF.Volume()
        assert abs(actual_volF - expected_volF) / expected_volF < 5e-3, (
            f"Volume: expected ~{expected_volF}, got {actual_volF}"
        )
    
        # Ensure we have exactly one solid
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        # Ensure rectangular cut did not introduce cylindrical faces
        assert final.faces("%CYLINDER").size() == 0, (
            f"Expected 0 cylindrical faces (rectangular hole), got {final.faces('%CYLINDER').size()}"
        )
    
        # Check translation: bounding box mins should be shifted by (tx,ty,tz) from unshifted mins.
        # Unshifted mins are approximately (-L/2, -W/2, -H/2) and zmax = H/2 + cap_h
        exp_xmin = -L/2 + tx
        exp_ymin = -W/2 + ty
        exp_zmin = -H/2 + tz
        assert abs(bbF.xmin - exp_xmin) < 1e-4, f"xmin after translate: expected {exp_xmin}, got {bbF.xmin}"
        assert abs(bbF.ymin - exp_ymin) < 1e-4, f"ymin after translate: expected {exp_ymin}, got {bbF.ymin}"
        assert abs(bbF.zmin - exp_zmin) < 1e-4, f"zmin after translate: expected {exp_zmin}, got {bbF.zmin}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00521025/gpt_generated.stl')
