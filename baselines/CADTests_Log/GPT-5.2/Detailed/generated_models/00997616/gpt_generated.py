import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def _bb_info(shape: cq.Shape) -> str:
        bb = shape.BoundingBox()
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}, "
            f"xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
            f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
            f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}"
        )
    
    
    def create_cad() -> cq.Workplane:
        # Parameters
        W = 1.30586
        H_rect = 0.616516
        H_total = 1.25576
        T = 0.023051
    
        cut_base = 0.019678
        cut_height = 0.101205
    
        halfW = W / 2.0
        tri_height = H_total - H_rect
    
        # Expected area/volume
        area_outer_expected = W * H_rect + 0.5 * W * tri_height
        area_expected = area_outer_expected - 2.0 * (0.5 * cut_base * cut_height)
        vol_expected = area_expected * T
        vol_outer_expected = area_outer_expected * T
    
        # -------------------------------------------------------------------------
        # Step 1: Create outer pentagon wire on XY
        # -------------------------------------------------------------------------
        outer = (
            cq.Workplane("XY")
            .moveTo(-halfW, 0.0)
            .lineTo(halfW, 0.0)
            .lineTo(halfW, H_rect)
            .lineTo(0.0, H_total)
            .lineTo(-halfW, H_rect)
            .close()
        )
        outer_wire = outer.wire().val()
    
        # --- Debug: Step 1 ---
        bb1 = outer_wire.BoundingBox()
        print("[Step 1 - Outer wire] BoundingBox:", _bb_info(outer_wire))
        print(f"[Step 1 - Outer wire] Expected: xlen~{W:.6f}, ylen~{H_total:.6f}, zlen~0")
        print(f"[Step 1 - Outer wire] Edges: {len(outer_wire.Edges())} (expected: 5)")
        print(
            "[Step 1 - Outer wire] "
            + ("PASS" if abs(bb1.xlen - W) < 2e-4 and abs(bb1.ylen - H_total) < 2e-4 else "MISMATCH: outer dims")
        )
    
        # -------------------------------------------------------------------------
        # Step 2: Extrude outer to thickness (blank)
        # -------------------------------------------------------------------------
        blank = outer.extrude(T)
    
        # --- Debug: Step 2 ---
        bb2 = blank.val().BoundingBox()
        vol2 = blank.val().Volume()
        print("[Step 2 - Extrude blank] BoundingBox:", _bb_info(blank.val()))
        print(f"[Step 2 - Extrude blank] Expected: xlen~{W:.6f}, ylen~{H_total:.6f}, zlen~{T:.6f}")
        print(f"[Step 2 - Extrude blank] Volume: {vol2:.9f}, Expected (no corner cuts): {vol_outer_expected:.9f}")
        print(f"[Step 2 - Extrude blank] Solids: {blank.solids().size()} (expected: 1)")
        print(
            "[Step 2 - Extrude blank] "
            + ("PASS" if abs(vol2 - vol_outer_expected) / vol_outer_expected < 1e-6 else "MISMATCH: blank volume")
        )
    
        # -------------------------------------------------------------------------
        # Step 3: Cut out bottom corner triangles by subtracting triangular prisms
        # -------------------------------------------------------------------------
        cutter_h = T * 3.0  # ensure it fully spans the plate thickness
    
        left_cut = (
            cq.Workplane("XY")
            .moveTo(-halfW, 0.0)
            .lineTo(-halfW + cut_base, 0.0)
            .lineTo(-halfW, cut_height)
            .close()
            .extrude(cutter_h)
        )
    
        right_cut = (
            cq.Workplane("XY")
            .moveTo(halfW, 0.0)
            .lineTo(halfW - cut_base, 0.0)
            .lineTo(halfW, cut_height)
            .close()
            .extrude(cutter_h)
        )
    
        cut_solid = blank.cut(left_cut).cut(right_cut)
    
        # --- Debug: Step 3 ---
        bb3 = cut_solid.val().BoundingBox()
        vol3 = cut_solid.val().Volume()
        print("[Step 3 - Corner cuts] BoundingBox:", _bb_info(cut_solid.val()))
        print(f"[Step 3 - Corner cuts] Expected: xlen~{W:.6f}, ylen~{H_total:.6f}, zlen~{T:.6f}")
        print(f"[Step 3 - Corner cuts] Volume: {vol3:.9f}, Expected: {vol_expected:.9f}")
        print(f"[Step 3 - Corner cuts] Solids: {cut_solid.solids().size()} (expected: 1)")
        print(
            "[Step 3 - Corner cuts] "
            + ("PASS" if abs(vol3 - vol_expected) / vol_expected < 0.02 else "MISMATCH: volume after cuts")
        )
    
        # -------------------------------------------------------------------------
        # Step 4: Rotate -90° about Z and translate to target center
        # -------------------------------------------------------------------------
        target_center = cq.Vector(0.605354, -0.75, 0.0)
    
        rotated = cut_solid.rotate((0, 0, 0), (0, 0, 1), -90)
        cen_r = rotated.val().Center()
        delta = target_center - cen_r
        result = rotated.translate((delta.x, delta.y, delta.z))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        cen4 = result.val().Center()
        print("[Step 4 - Rotate+Translate] BoundingBox:", _bb_info(result.val()))
        print(
            f"[Step 4 - Rotate+Translate] Center: ({cen4.x:.6f}, {cen4.y:.6f}, {cen4.z:.6f}) "
            f"Expected: ({target_center.x:.6f}, {target_center.y:.6f}, {target_center.z:.6f})"
        )
        print(f"[Step 4 - Rotate+Translate] Volume: {result.val().Volume():.9f}, Expected: {vol_expected:.9f}")
        print(
            "[Step 4 - Rotate+Translate] "
            + ("PASS" if (cen4 - target_center).Length < 1e-5 else "MISMATCH: center placement")
        )
    
        # -------------------------------------------------------------------------
        # --- Final object verification ---
        # -------------------------------------------------------------------------
        TOL = 2e-4
        solidF = result.val()
        bbF = solidF.BoundingBox()
        cenF = solidF.Center()
        volF = solidF.Volume()
    
        # After -90° rotation about Z: xlen and ylen swap
        assert abs(bbF.zlen - T) < 1e-6, f"Thickness zlen: expected {T}, got {bbF.zlen}"
        assert abs(bbF.xlen - H_total) < TOL, f"Post-rotation xlen: expected ~{H_total}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < TOL, f"Post-rotation ylen: expected ~{W}, got {bbF.ylen}"
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert abs(volF - vol_expected) / vol_expected < 0.02, f"Volume: expected ~{vol_expected}, got {volF}"
    
        assert abs(cenF.x - target_center.x) < 1e-5, f"Center X: expected {target_center.x}, got {cenF.x}"
        assert abs(cenF.y - target_center.y) < 1e-5, f"Center Y: expected {target_center.y}, got {cenF.y}"
        assert abs(cenF.z - target_center.z) < 1e-5, f"Center Z: expected {target_center.z}, got {cenF.z}"
    
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997616/gpt_generated.stl')
