import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        base_L = 1.5
        base_W = 1.2
        base_H = 0.147638
    
        pocket_L = 0.975
        pocket_W = 0.675
        pocket_depth = 0.11811  # cut down from top
    
        top2_L = 1.25274
        top2_W = 0.982742
        top2_H = 0.041339
    
        boss_L = 0.059055
        boss_W = 0.11811
        boss_H = 0.088583
    
        dist_from_end = 0.390573   # from end of 2nd rectangle (along its length -> X)
        dist_from_side = 0.314204  # from side of 2nd rectangle (along its width -> Y)
    
        # --- Step 1: Base rectangular solid ---
        result = cq.Workplane("XY").box(base_L, base_W, base_H, centered=True)
    
        # --- Step 2: Center pocket cut from the top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pocket_L, pocket_W)
            .cutBlind(-pocket_depth)
        )
    
        # --- Step 3: Add the centered second rectangle on top of the base ---
        # Place using workplane on base top; extrude upward
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(top2_L, top2_W)
            .extrude(top2_H)
        )
    
        # --- Step 4-5: Two mirrored bosses on top of second rectangle ---
        # Convert edge-distance constraints into center coordinates.
        # Along X: distance from end => boss center X offset magnitude:
        boss_x = (top2_L / 2.0) - dist_from_end - (boss_L / 2.0)
        # Along Y: distance from side => boss center Y offset magnitude:
        boss_y = (top2_W / 2.0) - dist_from_side - (boss_W / 2.0)
    
        # Put two bosses mirrored across Y (i.e., +Y and -Y), same X
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(boss_x, boss_y), (boss_x, -boss_y)])
            .rect(boss_L, boss_W)
            .extrude(boss_H)
        )
    
        # --- Step 6: Translate entire assembly so base is centered at +base_H/2 (base sits on Z=0) ---
        # Since base is centered at Z=0 initially, shift up by base_H/2.
        result = result.translate((0, 0, base_H / 2.0))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall XY extents should be governed by the base (largest footprint)
        assert abs(bb.xlen - base_L) < TOL, f"Overall X length: expected {base_L}, got {bb.xlen}"
        assert abs(bb.ylen - base_W) < TOL, f"Overall Y width: expected {base_W}, got {bb.ylen}"
    
        # Z extents: base from 0..base_H, then top2 and boss stacked above
        expected_zlen = base_H + top2_H + boss_H
        assert abs(bb.zmin - 0.0) < TOL, f"Overall Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Verify there is exactly one solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check: base + top2 + 2*boss - pocket
        expected_vol = (
            base_L * base_W * base_H
            + top2_L * top2_W * top2_H
            + 2.0 * (boss_L * boss_W * boss_H)
            - pocket_L * pocket_W * pocket_depth
        )
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # All faces should be planar (only boxes/cuts, no cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Pocket existence sanity: point inside pocket void should be outside solid.
        # Pocket is centered, cut from base top down by pocket_depth.
        # Choose a point slightly below base top (after translation, base top at z=base_H).
        pocket_test_pt = (0.0, 0.0, base_H - pocket_depth / 2.0)
        assert not solid.isInside(pocket_test_pt, tolerance=1e-9), (
            f"Pocket void check: expected point {pocket_test_pt} to be outside solid, but it is inside"
        )
    
        # Boss placement checks using isInside at their centers near top of bosses.
        # After translation:
        # - Second rectangle sits on top of base: z in [base_H, base_H+top2_H]
        # - Bosses sit on top of second: z in [base_H+top2_H, base_H+top2_H+boss_H]
        boss_center_z = base_H + top2_H + boss_H * 0.5
        boss1_center = (boss_x, boss_y, boss_center_z)
        boss2_center = (boss_x, -boss_y, boss_center_z)
        assert solid.isInside(boss1_center, tolerance=1e-9), f"Boss1 center expected inside solid at {boss1_center}"
        assert solid.isInside(boss2_center, tolerance=1e-9), f"Boss2 center expected inside solid at {boss2_center}"
    
        # Mirror symmetry check: center of mass Y should be ~0 (symmetric about XZ plane)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"Center of mass Y symmetry: expected ~0, got {com.y}"
    
        # The very top face should be at expected Z max
        top_faces = result.faces(">Z")
        assert top_faces.size() >= 1, f"Top faces: expected >=1, got {top_faces.size()}"
        top_z = top_faces.val().CenterOfBoundBox().z
        assert abs(top_z - (expected_zlen)) < 5e-3, f"Top face Z: expected ~{expected_zlen}, got {top_z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00522865/gpt_generated.stl')
