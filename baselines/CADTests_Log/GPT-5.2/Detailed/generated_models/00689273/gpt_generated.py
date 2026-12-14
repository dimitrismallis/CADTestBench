import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        cyl_h = 0.325804
        cyl_d = 0.651607
        cyl_r = cyl_d / 2.0
    
        blk_w = 0.201998   # along Y
        blk_h = 0.065161   # along Z
        blk_l = 0.839006   # along X (longer than cylinder diameter)
    
        # Placement tweaks/margins
        z_overlap = 0.002   # ensure block intersects cylinder (no air gap)
        x_overlap = 0.003   # ensure block intersects cylinder on the side
    
        # Derived placement:
        # Cylinder centered at origin, z spans [-cyl_h/2, +cyl_h/2]
        cyl_top_z = cyl_h / 2.0
    
        # Place block on +X side ("one sector of curved surface"), centered in Y.
        # Make it protrude outward while still slightly overlapping into cylinder in X.
        blk_center_x = (cyl_r - x_overlap) + (blk_l / 2.0)
    
        # Make the block sit on/into the top surface (with overlap) so union fuses.
        # Block bottom = cyl_top_z - z_overlap
        blk_center_z = (cyl_top_z - z_overlap) + (blk_h / 2.0)
    
        # --- Step 1: Base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * cyl_r**2 * cyl_h
        print("[Step 1 - Cylinder] BoundingBox "
              f"x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} "
              f"(expected ~{cyl_d:.6f}, {cyl_d:.6f}, {cyl_h:.6f})")
        print(f"[Step 1 - Cylinder] Volume={s1.Volume():.9f} (expected ~{expected_vol1:.9f})")
        print(f"[Step 1 - Cylinder] Faces={result.faces().size()} (expected 3 for a simple cylinder)")
        pass1 = (abs(bb1.xlen - cyl_d) < 1e-4 and abs(bb1.ylen - cyl_d) < 1e-4 and abs(bb1.zlen - cyl_h) < 1e-4)
        print(f"[Step 1 - Cylinder] {'PASS' if pass1 else 'MISMATCH: cylinder dimensions off'}")
    
        # --- Step 2: Rectangular block (positioned outward and on top) ---
        block = (
            cq.Workplane("XY")
            .box(blk_l, blk_w, blk_h, centered=True)
            .translate((blk_center_x, 0.0, blk_center_z))
        )
    
        # --- Debug: Step 2 ---
        s2 = block.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = blk_l * blk_w * blk_h
        blk_bottom_z = blk_center_z - blk_h / 2.0
        blk_top_z = blk_center_z + blk_h / 2.0
        blk_min_x = blk_center_x - blk_l / 2.0
        print("[Step 2 - Block] BoundingBox "
              f"x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} "
              f"(expected {blk_l:.6f}, {blk_w:.6f}, {blk_h:.6f})")
        print(f"[Step 2 - Block] Center={s2.Center()}")
        print(f"[Step 2 - Block] z bottom={blk_bottom_z:.6f} (cyl top={cyl_top_z:.6f}, expected bottom <= top for fusion)")
        print(f"[Step 2 - Block] x min={blk_min_x:.6f} (cyl +X side={cyl_r:.6f}, expected min < cyl_r for fusion)")
        print(f"[Step 2 - Block] Volume={s2.Volume():.9f} (expected ~{expected_vol2:.9f})")
        print(f"[Step 2 - Block] Faces={block.faces().size()} (expected 6 for a box)")
        pass2 = (abs(bb2.xlen - blk_l) < 1e-4 and abs(bb2.ylen - blk_w) < 1e-4 and abs(bb2.zlen - blk_h) < 1e-4)
        print(f"[Step 2 - Block] {'PASS' if pass2 else 'MISMATCH: block dimensions off'}")
    
        # --- Step 3: Union (should fuse into one solid because of overlaps) ---
        result = result.union(block)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        print("[Step 3 - Union] BoundingBox "
              f"x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f} "
              f"(zmax should be > cyl top {cyl_top_z:.6f})")
        print(f"[Step 3 - Union] Volume={s3.Volume():.9f}")
        print(f"[Step 3 - Union] Solids={result.solids().size()} (expected 1)")
        print(f"[Step 3 - Union] Faces={result.faces().size()}, CylFaces={result.faces('%Cylinder').size()}, PlaneFaces={result.faces('%Plane').size()}")
        pass3 = (result.solids().size() == 1)
        print(f"[Step 3 - Union] {'PASS' if pass3 else 'MISMATCH: still multiple solids (not fused)'}")
    
        # --- Final object verification ---
        TOL = 5e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # 1) Single fused solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # 2) Cylinder defines minimum Z (block is above top, with tiny overlap into top only)
        expected_zmin = -cyl_h / 2.0
        assert abs(bb.zmin - expected_zmin) < TOL, f"zmin: expected ~{expected_zmin}, got {bb.zmin}"
    
        # 3) Overall Y size should be governed by max(cylinder diameter, block width)
        expected_y = max(cyl_d, blk_w)
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected ~{expected_y}, got {bb.ylen}"
    
        # 4) Overall Z max should reach cylinder top plus most of block height (minus overlap)
        expected_zmax = cyl_top_z + blk_h - z_overlap
        assert abs(bb.zmax - expected_zmax) < TOL, f"zmax: expected ~{expected_zmax}, got {bb.zmax}"
    
        expected_zlen = expected_zmax - expected_zmin
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z len: expected ~{expected_zlen}, got {bb.zlen}"
    
        # 5) Overall X: cylinder spans [-r, +r], block spans [cyl_r - x_overlap, cyl_r - x_overlap + blk_l]
        expected_xmin = -cyl_r
        expected_xmax = (cyl_r - x_overlap) + blk_l
        expected_xlen = expected_xmax - expected_xmin
        assert abs(bb.xmin - expected_xmin) < TOL, f"xmin: expected ~{expected_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - expected_xmax) < TOL, f"xmax: expected ~{expected_xmax}, got {bb.xmax}"
        assert abs(bb.xlen - expected_xlen) < 2e-3, f"xlen: expected ~{expected_xlen}, got {bb.xlen}"
    
        # 6) Volume sanity: union volume should be less than cyl + block (because of overlap), but greater than cyl
        vol_cyl = math.pi * cyl_r**2 * cyl_h
        vol_blk = blk_l * blk_w * blk_h
        vol = solid.Volume()
        assert vol > vol_cyl, f"Volume should be > cylinder volume {vol_cyl}, got {vol}"
        assert vol < vol_cyl + vol_blk, f"Volume should be < cyl+blk {vol_cyl + vol_blk}, got {vol}"
    
        # 7) Feature presence: should still have at least one cylindrical face (outer cylinder)
        assert result.faces("%Cylinder").size() >= 1, f"Expected at least 1 cylindrical face, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00689273/gpt_generated.stl')
