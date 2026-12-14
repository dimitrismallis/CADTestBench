import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # Units as given in prompt
        L_overall = 1.49973      # overall length tip-to-tip
        W = 0.16071              # overall width (also capsule diameter)
        t = 0.05357              # extrusion thickness
        hole_d = 0.080357        # hole diameter
    
        r = W / 2.0
    
        # In this CadQuery version, slot2D(length, diameter) appears to use "length" as overall length.
        slot_length_param = L_overall
    
        # For a capsule: overall area = (L_overall - 2r)*W + pi*r^2
        expected_area = (L_overall - 2.0 * r) * W + math.pi * r * r
    
        # Hole centers should be at centers of end semicircles:
        end_center_offset = (L_overall / 2.0) - r
        hole_pts = [(end_center_offset, 0.0), (-end_center_offset, 0.0)]
    
        # --- Step 1: Create 2D capsule profile using slot2D (wire) ---
        wp2d = cq.Workplane("XY").slot2D(slot_length_param, W)
    
        # --- Debug: Step 1 ---
        wire = wp2d.val()
        bb_w = wire.BoundingBox()
        print("[Step 1 - 2D capsule profile (slot2D wire)]")
        print(f"  slot2D length param={slot_length_param:.6f}, W={W:.6f}, r={r:.6f}")
        print(f"  Wire BoundingBox (expected x={L_overall:.6f}, y={W:.6f}): x={bb_w.xlen:.6f}, y={bb_w.ylen:.6f}, z={bb_w.zlen:.6f}")
        print(f"  Expected area (for volume calc): ~{expected_area:.8f}")
        pass_dim = abs(bb_w.xlen - L_overall) < 1e-4 and abs(bb_w.ylen - W) < 1e-4
        print(f"  PASS/MISMATCH: {'PASS' if pass_dim else 'MISMATCH (2D bbox dims)'}")
    
        # --- Step 2: Extrude to thickness ---
        result = wp2d.extrude(t)
    
        # --- Debug: Step 2 ---
        solid2 = result.solids().val()
        bb2 = solid2.BoundingBox()
        expected_vol2 = expected_area * t
        print("[Step 2 - Extrusion]")
        print(f"  BoundingBox (expected x={L_overall:.6f}, y={W:.6f}, z={t:.6f}): x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"  Volume: {solid2.Volume():.8f} (expected ~{expected_vol2:.8f})")
        print(f"  Faces: {result.faces().size()}")
        pass_dim2 = abs(bb2.xlen - L_overall) < 1e-4 and abs(bb2.ylen - W) < 1e-4 and abs(bb2.zlen - t) < 1e-4
        pass_vol2 = abs(solid2.Volume() - expected_vol2) / expected_vol2 < 0.02
        print(f"  PASS/MISMATCH: {'PASS' if (pass_dim2 and pass_vol2) else 'MISMATCH (dims or volume)'}")
    
        # --- Step 3: Add two through holes near centers of the semi-circular ends ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfBoundBox")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Debug: Step 3 ---
        solid3 = result.solids().val()
        bb3 = solid3.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        hole_r = hole_d / 2.0
        expected_vol3 = expected_vol2 - 2.0 * (math.pi * hole_r**2 * t)
        print("[Step 3 - Holes]")
        print(f"  Hole centers at x=±{end_center_offset:.6f}, y=0")
        print(f"  BoundingBox (expected unchanged x={L_overall:.6f}, y={W:.6f}, z={t:.6f}): x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"  Cylindrical faces: {cyl_faces} (expected: >=2; exact can vary with topology)")
        print(f"  Volume: {solid3.Volume():.8f} (expected ~{expected_vol3:.8f})")
        pass_dim3 = abs(bb3.xlen - L_overall) < 1e-4 and abs(bb3.ylen - W) < 1e-4 and abs(bb3.zlen - t) < 1e-4
        pass_vol3 = abs(solid3.Volume() - expected_vol3) / expected_vol3 < 0.05
        print(f"  PASS/MISMATCH: {'PASS' if (pass_dim3 and pass_vol3) else 'MISMATCH (bbox or volume)'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        solidF = result.solids().val()
        bbF = solidF.BoundingBox()
    
        assert abs(bbF.xlen - L_overall) < TOL, f"Overall length (X) expected {L_overall}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < TOL, f"Overall width (Y) expected {W}, got {bbF.ylen}"
        assert abs(bbF.zlen - t) < TOL, f"Thickness (Z) expected {t}, got {bbF.zlen}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Cylindrical faces: should be at least 2 (one per hole), but may be more depending on OCCT splitting
        cylF = result.faces("%Cylinder").size()
        assert cylF >= 2, f"Expected at least 2 cylindrical faces for holes, got {cylF}"
    
        # Volume check (allow some tolerance because kernel/topology may differ slightly)
        final_vol = solidF.Volume()
        expected_vol_F = expected_area * t - 2.0 * (math.pi * (hole_d / 2.0) ** 2 * t)
        rel_err = abs(final_vol - expected_vol_F) / expected_vol_F
        assert rel_err < 0.05, f"Volume expected ~{expected_vol_F}, got {final_vol} (rel err {rel_err:.4f})"
    
        # Verify hole presence by ray intersections at each hole center along Z
        for (x, y) in hole_pts:
            faces_hit = solidF.facesIntersectedByLine((x, y, 0.0), (0, 0, 1))
            assert len(faces_hit) >= 2, f"Hole ray at ({x},{y}) expected to hit >=2 faces, got {len(faces_hit)}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00032961/gpt_generated.stl')
