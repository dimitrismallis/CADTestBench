import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}, "
            f"xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
            f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
            f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}"
        )
    
    
    def create_cad() -> cq.Workplane:
        # Dimensions (units as given)
        L = 0.990099
        W = 0.415842
        H = 0.990099
    
        hole_d = 0.471867
        pipe_od = 0.517113
        pipe_h = 0.334158
    
        tx, ty, tz = (0.0, -0.207921, 0.025308)
    
        TOL = 1e-4
    
        # NOTE: hole_d > W, so the "circular hole" necessarily breaks out of the block sides.
        # Therefore volume-based expectations for a perfect cylinder through the full block are not valid.
    
        # --- Step 1: Base block ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print("[Step 1 - Base block]")
        print(f"  BB: {_bb_str(bb)}")
        print(f"  Expected lens: x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"  Volume: {vol:.9f} (reference)")
        print(f"  Faces: {result.faces().size()} (expected 6)")
        print(
            "  "
            + (
                "PASS"
                if (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL)
                else "MISMATCH: base dimensions"
            )
        )
    
        # --- Step 2: Cut "circular hole" from top (will break out due to W < hole_d) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(hole_d / 2.0)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Hole cutThruAll]")
        print(f"  BB: {_bb_str(bb)} (should be close to base; minor kernel tolerances possible)")
        print(f"  Volume: {vol:.9f} (not compared to ideal cylinder due to side breakout)")
        print(f"  Cylindrical faces: {cyl_faces} (expected >= 1)")
        print(
            "  "
            + (
                "PASS"
                if (abs(bb.xlen - L) < 5e-3 and abs(bb.ylen - W) < 5e-3 and abs(bb.zlen - H) < 5e-3 and cyl_faces >= 1)
                else "MISMATCH: hole step"
            )
        )
    
        # --- Step 3: Hollow pipe: annulus on top (ID matches hole, OD as given), extrude up ---
        # Use Sketch with subtract to force an annulus region.
        annulus_sk = (
            cq.Sketch()
            .circle(pipe_od / 2.0)
            .circle(hole_d / 2.0, mode="s")
        )
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .placeSketch(annulus_sk)
            .extrude(pipe_h)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        expected_zlen = H + pipe_h
        expected_ylen = max(W, pipe_od)  # pipe OD defines overall ylen
        print("[Step 3 - Pipe annulus extrude]")
        print(f"  BB: {_bb_str(bb)}")
        print(f"  Expected zlen: {expected_zlen:.6f}")
        print(f"  Expected ylen: {expected_ylen:.6f}")
        print(f"  Volume: {vol:.9f} (reference)")
        print(f"  Cylindrical faces: {cyl_faces} (expected >= 2)")
        print(
            "  "
            + (
                "PASS"
                if (abs(bb.zlen - expected_zlen) < 5e-3 and abs(bb.ylen - expected_ylen) < 5e-3 and cyl_faces >= 2)
                else "MISMATCH: pipe step"
            )
        )
    
        # --- Step 4: Translate assembly ---
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_xlen = L
        expected_ylen = max(W, pipe_od)
        expected_zlen = H + pipe_h
        expected_zmin = (-H / 2.0) + tz
        expected_zmax = (H / 2.0 + pipe_h) + tz
        expected_ymin = (-expected_ylen / 2.0) + ty
        expected_ymax = (expected_ylen / 2.0) + ty
        print("[Step 4 - Translate]")
        print(f"  BB: {_bb_str(bb)}")
        print(f"  Expected lens: x={expected_xlen:.6f}, y={expected_ylen:.6f}, z={expected_zlen:.6f}")
        print(f"  Expected ymin/ymax: {expected_ymin:.6f} / {expected_ymax:.6f}")
        print(f"  Expected zmin/zmax: {expected_zmin:.6f} / {expected_zmax:.6f}")
        print(f"  Volume: {vol:.9f} (reference)")
        print(
            "  "
            + (
                "PASS"
                if (
                    abs(bb.xlen - expected_xlen) < TOL
                    and abs(bb.ylen - expected_ylen) < 5e-3
                    and abs(bb.zlen - expected_zlen) < 5e-3
                    and abs(bb.ymin - expected_ymin) < 5e-3
                    and abs(bb.ymax - expected_ymax) < 5e-3
                    and abs(bb.zmin - expected_zmin) < 5e-3
                    and abs(bb.zmax - expected_zmax) < 5e-3
                )
                else "MISMATCH: translation / placement"
            )
        )
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xlen = L
        expected_ylen = max(W, pipe_od)
        expected_zlen = H + pipe_h
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Overall extents: pipe OD dominates Y, base dominates X, and Z includes pipe height
        assert abs(bb.xlen - expected_xlen) < 1e-4, f"X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < 5e-3, f"Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < 5e-3, f"Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Placement after translation
        expected_zmin = (-H / 2.0) + tz
        expected_zmax = (H / 2.0 + pipe_h) + tz
        expected_ymin = (-expected_ylen / 2.0) + ty
        expected_ymax = (expected_ylen / 2.0) + ty
    
        assert abs(bb.ymin - expected_ymin) < 5e-3, f"Ymin: expected {expected_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax) < 5e-3, f"Ymax: expected {expected_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - expected_zmin) < 5e-3, f"Zmin: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < 5e-3, f"Zmax: expected {expected_zmax}, got {bb.zmax}"
    
        # Feature sanity: should have cylindrical faces from hole/pipe (counts may vary with breakout)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >= 2, got {cyl_faces}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681399/gpt_generated.stl')
