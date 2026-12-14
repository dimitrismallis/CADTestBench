import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------
        # Parameters (mm)
        # -----------------------
        outer_r = 20.0
        outer_h = 10.0
    
        inner_r = 8.0
        inner_h = 6.0  # boss height above outer cylinder
    
        # Rectangle cut (a small pocket in the outer cylinder, on right side of inner cyl)
        cut_w = 8.0     # along X
        cut_l = 6.0     # along Y
        cut_depth = 4.0 # cut down from top of outer cylinder, must be < outer_h and not reach into boss
        # Place rectangle so its left edge is slightly to the right of inner cylinder OD
        # inner cylinder OD is at x = inner_r; we offset the rectangle center to inner_r + gap + cut_w/2
        gap = 2.0
        cut_center_x = inner_r + gap + cut_w / 2.0
        cut_center_y = 0.0
    
        # Tolerances
        TOL = 1e-2
        VOL_REL_TOL = 0.03  # 3%
    
        # -----------------------
        # Step 1: Outer cylinder
        # -----------------------
        result = cq.Workplane("XY").circle(outer_r).extrude(outer_h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * outer_r**2 * outer_h
        print("[Step 1 - Outer cylinder]")
        print(f"  BoundingBox (x,y,z)=({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) expected (~{2*outer_r:.3f}, ~{2*outer_r:.3f}, {outer_h:.3f})")
        print(f"  Volume={s1.Volume():.3f} expected~{expected_vol1:.3f}")
        print(f"  Faces={result.faces().size()} expected=3 (top,bottom,side)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected=1")
        print("  " + ("PASS" if (abs(bb1.xlen - 2*outer_r) < TOL and abs(bb1.zlen - outer_h) < TOL and result.faces('%Cylinder').size() == 1) else "MISMATCH"))
    
        # -----------------------
        # Step 2: Inner cylinder (boss) in the middle, extruded upward from top face
        # -----------------------
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .extrude(inner_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 + math.pi * inner_r**2 * inner_h
        print("[Step 2 - Add inner cylinder boss]")
        print(f"  BoundingBox (x,y,z)=({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) expected (~{2*outer_r:.3f}, ~{2*outer_r:.3f}, {outer_h+inner_h:.3f})")
        print(f"  Volume={s2.Volume():.3f} expected~{expected_vol2:.3f}")
        print(f"  Faces={result.faces().size()} (informational)")
        print(f"  Cylindrical faces={result.faces('%Cylinder').size()} expected=2 (outer wall + boss wall)")
        print("  " + ("PASS" if (abs(bb2.zlen - (outer_h + inner_h)) < TOL and result.faces('%Cylinder').size() == 2) else "MISMATCH"))
    
        # -----------------------
        # Step 3: Cut a small rectangle in the first cylinder, on right side of inner cylinder
        # (Pocket from the top face of the OUTER cylinder only; so we cut down cut_depth from z=outer_h)
        # -----------------------
        # Workplane placed on the top face of the outer cylinder: that's the second-to-last top planar face by Z.
        # (The very top face is at z=outer_h+inner_h; we want the planar annulus at z=outer_h.)
        result = (
            result
            .faces("%Plane").faces(">Z[-2]")  # planar face at z=outer_h
            .workplane(centerOption="CenterOfMass")
            .center(cut_center_x, cut_center_y)
            .rect(cut_w, cut_l)
            .cutBlind(-cut_depth)  # negative to cut downward from that face
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        expected_vol3 = expected_vol2 - (cut_w * cut_l * cut_depth)
        cyl_faces3 = result.faces("%Cylinder").size()
        print("[Step 3 - Rectangular pocket cut in outer cylinder]")
        print(f"  BoundingBox (x,y,z)=({bb3.xlen:.3f}, {bb3.ylen:.3f}, {bb3.zlen:.3f}) expected (same as step2 z={outer_h+inner_h:.3f})")
        print(f"  Volume={s3.Volume():.3f} expected~{expected_vol3:.3f} (approx, assumes full rectangular prism removed)")
        print(f"  Faces=%d (informational)" % result.faces().size())
        print(f"  Cylindrical faces={cyl_faces3} expected=2 (cut shouldn't change cylinder count)")
        # Pocket should add planar faces; just check planar face count increased vs step2 (soft)
        planar_faces3 = result.faces("%Plane").size()
        print(f"  Planar faces={planar_faces3} (informational; should be > step2)")
        print("  " + ("PASS" if (abs(bb3.zlen - (outer_h + inner_h)) < TOL and cyl_faces3 == 2) else "MISMATCH"))
    
        # -----------------------
        # --- Final object verification ---
        # -----------------------
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - 2 * outer_r) < TOL, f"Overall X size: expected {2*outer_r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_r) < TOL, f"Overall Y size: expected {2*outer_r}, got {bb.ylen}"
        assert abs(bb.zlen - (outer_h + inner_h)) < TOL, f"Overall Z size: expected {outer_h+inner_h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at z=0 expected, got zmin={bb.zmin}"
        assert abs(bb.zmax - (outer_h + inner_h)) < TOL, f"Top at z={outer_h+inner_h} expected, got zmax={bb.zmax}"
    
        # Should remain centered on origin in X/Y (despite cut being asymmetric, bbox should still be symmetric because outer cylinder limits dominate)
        # Center-of-bounding-box should be near (0,0,(outer_h+inner_h)/2)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected ~0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBoundBox Y: expected ~0, got {cbb.y}"
        assert abs(cbb.z - (outer_h + inner_h) / 2) < TOL, f"CenterOfBoundBox Z: expected {(outer_h+inner_h)/2}, got {cbb.z}"
    
        # Feature checks
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 2, f"Expected 2 cylindrical faces (outer + boss), got {result.faces('%Cylinder').size()}"
    
        # Pocket existence: at a point inside the pocket volume, the solid should be NOT inside
        # Choose a point near the pocket center, slightly below the outer top face.
        probe_void = (cut_center_x, cut_center_y, outer_h - cut_depth / 2.0)
        assert not solid.isInside(probe_void, tolerance=1e-6), f"Pocket probe point expected void, but isInside returned True at {probe_void}"
    
        # Boss should remain: at point inside boss above outer cylinder, should be inside
        probe_boss = (0.0, 0.0, outer_h + inner_h / 2.0)
        assert solid.isInside(probe_boss, tolerance=1e-6), f"Boss probe point expected solid, but isInside returned False at {probe_boss}"
    
        # Volume check (approx): rectangle may not fully remove prism if it extends beyond cylinder boundary.
        # Ensure our rectangle is fully within the outer radius in Y and X extents:
        # For Y: half cut_l <= outer_r is enough; for X: far edge must be <= outer_r.
        far_x = cut_center_x + cut_w / 2.0
        assert far_x <= outer_r + 1e-6, f"Cut rectangle exceeds outer cylinder radius in +X: far_x={far_x} > outer_r={outer_r}"
        assert (abs(cut_center_y) + cut_l / 2.0) <= outer_r + 1e-6, f"Cut rectangle exceeds outer cylinder radius in Y."
    
        expected_vol = expected_vol3
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < VOL_REL_TOL, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}, rel_err={rel_err:.3%}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00520671/gpt_generated.stl')
