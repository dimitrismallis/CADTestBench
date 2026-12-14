import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        DIM_TOL = 1e-4
        CTR_TOL = 1e-6
    
        # Parameters
        base_L = 0.5
        base_W = 0.75
        tier_L = 0.5
        tier_W = 0.35
        h1 = 0.15
        h2 = 0.15
        hole_d = 0.2
        hole_r = hole_d / 2.0
        total_h = h1 + h2
    
        # Upper tier flush to +Y edge of base
        tier_y_offset = (base_W / 2.0 - tier_W / 2.0)
    
        # --- Step 1: Base block (centered about origin by default) ---
        result = cq.Workplane("XY").rect(base_L, base_W).extrude(h1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_vol1 = base_L * base_W * h1
        print("[Step 1 - Base] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.4f}, {bb1.ylen:.4f}, {bb1.zlen:.4f}) expected ({base_L:.4f},{base_W:.4f},{h1:.4f})")
        print(f"[Step 1 - Base] Volume: {s1.Volume():.6f} expected {exp_vol1:.6f}")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} expected 6")
        ok1 = (abs(bb1.xlen-base_L) < DIM_TOL and abs(bb1.ylen-base_W) < DIM_TOL and abs(bb1.zlen-h1) < DIM_TOL)
        print(f"[Step 1 - Base] {'PASS' if ok1 else 'MISMATCH: base dimensions not as expected'}")
    
        # --- Step 2: Upper tier on top, offset in +Y (stair step) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, tier_y_offset)
            .rect(tier_L, tier_W)
            .extrude(h2)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        exp_vol2 = exp_vol1 + tier_L * tier_W * h2
        print("[Step 2 - Tier] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.4f}, {bb2.ylen:.4f}, {bb2.zlen:.4f}) expected ({base_L:.4f},{base_W:.4f},{total_h:.4f})")
        print(f"[Step 2 - Tier] Volume: {s2.Volume():.6f} expected {exp_vol2:.6f} (base + tier)")
        print(f"[Step 2 - Tier] Faces: {result.faces().size()} (informational)")
        ok2_dims = (abs(bb2.xlen-base_L) < DIM_TOL and abs(bb2.ylen-base_W) < DIM_TOL and abs(bb2.zlen-total_h) < DIM_TOL)
        ok2_vol = abs(s2.Volume() - exp_vol2) / exp_vol2 < 1e-3
        print(f"[Step 2 - Tier] {'PASS' if (ok2_dims and ok2_vol) else 'MISMATCH: tier build differs from expected'}")
    
        # --- Step 3: Through-hole using explicit cutter solid ---
        # Main solid is centered about Z=0 (because base extrude starts at z=0? Actually extrude from XY makes z in [0,h1] by default,
        # BUT because we extruded the base from XY, the base spans z=[0, h1], then tier spans z=[h1, h1+h2].
        # So current solid spans z=[0, total_h]. We'll keep that convention for the cutter too (no need to center yet).
        cutter = (
            cq.Workplane("XY")
            .center(0, tier_y_offset)
            .circle(hole_r)
            .extrude(total_h)  # spans z=[0,total_h]
        )
    
        result = result.cut(cutter)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        exp_hole_vol = math.pi * (hole_r**2) * total_h
        exp_vol3 = exp_vol2 - exp_hole_vol
        print("[Step 3 - Hole] BoundingBox (xlen,ylen,zlen): "
              f"({bb3.xlen:.4f}, {bb3.ylen:.4f}, {bb3.zlen:.4f}) expected unchanged ({base_L:.4f},{base_W:.4f},{total_h:.4f})")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} expected 1")
        print(f"[Step 3 - Hole] Volume: {s3.Volume():.6f} expected ~{exp_vol3:.6f} (minus full-height hole)")
        ok3_dims = (abs(bb3.xlen-base_L) < DIM_TOL and abs(bb3.ylen-base_W) < DIM_TOL and abs(bb3.zlen-total_h) < DIM_TOL)
        ok3_cyl = (cyl_faces == 1)
        ok3_vol = abs(s3.Volume() - exp_vol3) / exp_vol3 < 0.02
        print(f"[Step 3 - Hole] {'PASS' if (ok3_dims and ok3_cyl and ok3_vol) else 'MISMATCH: hole feature unexpected'}")
    
        # --- Step 4: Center at origin using bounding-box center ---
        bb_pre = result.val().BoundingBox()
        cx = (bb_pre.xmin + bb_pre.xmax) / 2.0
        cy = (bb_pre.ymin + bb_pre.ymax) / 2.0
        cz = (bb_pre.zmin + bb_pre.zmax) / 2.0
        result = result.translate((-cx, -cy, -cz))
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        c4x = (bb4.xmin + bb4.xmax) / 2.0
        c4y = (bb4.ymin + bb4.ymax) / 2.0
        c4z = (bb4.zmin + bb4.zmax) / 2.0
        print("[Step 4 - Center] BoundingBox center after translate: "
              f"({c4x:.6f}, {c4y:.6f}, {c4z:.6f}) expected (0,0,0)")
        print("[Step 4 - Center] BoundingBox (xlen,ylen,zlen): "
              f"({bb4.xlen:.4f}, {bb4.ylen:.4f}, {bb4.zlen:.4f}) expected ({base_L:.4f},{base_W:.4f},{total_h:.4f})")
        ok4 = (abs(c4x) < CTR_TOL and abs(c4y) < CTR_TOL and abs(c4z) < CTR_TOL)
        print(f"[Step 4 - Center] {'PASS' if ok4 else 'MISMATCH: not centered at origin'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - base_L) < DIM_TOL, f"X length: expected {base_L}, got {bb.xlen}"
        assert abs(bb.ylen - base_W) < DIM_TOL, f"Y width: expected {base_W}, got {bb.ylen}"
        assert abs(bb.zlen - total_h) < DIM_TOL, f"Z height: expected {total_h}, got {bb.zlen}"
    
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < CTR_TOL and abs(cbb.y) < CTR_TOL and abs(cbb.z) < CTR_TOL, (
            f"Not centered at origin (bbox center): expected (0,0,0), got ({cbb.x},{cbb.y},{cbb.z})"
        )
    
        cyl = result.faces("%Cylinder").size()
        assert cyl == 1, f"Cylindrical faces: expected 1 (single thru-hole), got {cyl}"
    
        exp_vol_total = exp_vol2 - math.pi * (hole_r**2) * total_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol_total) / exp_vol_total < 0.02, (
            f"Volume mismatch: expected ~{exp_vol_total}, got {actual_vol}"
        )
    
        # Hole emptiness at mid-height (z=0 after centering)
        assert not solid.isInside((0.0, tier_y_offset, 0.0), tolerance=1e-6), (
            "Hole axis point at mid-height should be void but is inside the solid."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998843/gpt_generated.stl')
