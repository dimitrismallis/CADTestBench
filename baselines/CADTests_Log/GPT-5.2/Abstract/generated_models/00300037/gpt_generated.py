import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _print_state(tag: str, wp: cq.Workplane, expected_bbox=None):
        shp = wp.val()
        bb = shp.BoundingBox()
        vol = shp.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
    
        print(f"[{tag}] Solids: {solids}")
        print(
            f"[{tag}] BoundingBox: xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} "
            f"(xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, "
            f"zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
        )
        print(f"[{tag}] Volume: {vol:.3f}")
        print(f"[{tag}] Faces: {faces}, Edges: {edges}")
        if expected_bbox is not None:
            ex, ey, ez = expected_bbox
            ok = (abs(bb.xlen - ex) < 1e-6 and abs(bb.ylen - ey) < 1e-6 and abs(bb.zlen - ez) < 1e-6)
            print(f"[{tag}] Expected bbox: xlen={ex:.3f}, ylen={ey:.3f}, zlen={ez:.3f}")
            print(f"[{tag}] {'PASS' if ok else 'MISMATCH: bounding box differs from expected'}")
    
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        outer_w = 80.0
        outer_h = 60.0
    
        leg_t = 12.0
        bottom_t = 12.0
    
        H = 25.0
    
        pad = 18.0
        overlap = 2.0  # (a) pad overlaps INTO the U by this amount, (b) also protrudes OUTWARD by this amount
    
        inner_w = outer_w - 2 * leg_t
        inner_h = outer_h - bottom_t  # leaves bottom bar
        # (inner cutout reaches the top edge, leaving a "U" opening at the top)
        inner_center_y = bottom_t / 2.0
    
        # ---------------- Step 1: U-shaped body ----------------
        result = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .rect(inner_w, inner_h, centered=True)
            .translate((0, inner_center_y, 0))  # shift only the inner rectangle upward
            .extrude(H)
        )
    
        # --- Debug: Step 1 ---
        expected_u_bbox = (outer_w, outer_h, H)
        _print_state("Step 1 - U body", result, expected_bbox=expected_u_bbox)
        u_expected_area = outer_w * outer_h - inner_w * inner_h
        u_expected_vol = u_expected_area * H
        print(f"[Step 1 - U body] Expected U area (XY): {u_expected_area:.3f}")
        print(f"[Step 1 - U body] Expected U volume: {u_expected_vol:.3f}")
        print(
            f"[Step 1 - U body] "
            f"{'PASS' if abs(result.val().Volume() - u_expected_vol)/u_expected_vol < 0.02 else 'MISMATCH: volume not within 2%'}"
        )
    
        # ---------------- Step 2: Left square pad (bottom-left) ----------------
        left_center_x = -outer_w / 2.0 + pad / 2.0 - overlap
        left_center_y = -outer_h / 2.0 + pad / 2.0 - overlap
    
        left_pad = (
            cq.Workplane("XY")
            .center(left_center_x, left_center_y)
            .rect(pad, pad)
            .extrude(H)
        )
    
        result = result.union(left_pad)
    
        # --- Debug: Step 2 ---
        _print_state("Step 2 - Add left pad (union)", result)
        bb2 = result.val().BoundingBox()
        # With this placement, the pad protrudes outward by 'overlap' (not by pad-overlap).
        expected_xlen2 = outer_w + overlap          # extends to the left by overlap
        expected_ylen2 = outer_h + overlap          # extends to the bottom by overlap
        print(f"[Step 2 - Add left pad (union)] Expected xlen: {expected_xlen2:.3f} (outer_w + overlap)")
        print(f"[Step 2 - Add left pad (union)] Expected ylen: {expected_ylen2:.3f} (outer_h + overlap)")
        ok2 = abs(bb2.xlen - expected_xlen2) < 1e-6 and abs(bb2.ylen - expected_ylen2) < 1e-6 and abs(bb2.zlen - H) < 1e-6
        print(f"[Step 2 - Add left pad (union)] {'PASS' if ok2 else 'MISMATCH: bbox not matching expected after left pad'}")
    
        # ---------------- Step 3: Right square pad (bottom-right) ----------------
        right_center_x = outer_w / 2.0 - pad / 2.0 + overlap
        right_center_y = -outer_h / 2.0 + pad / 2.0 - overlap
    
        right_pad = (
            cq.Workplane("XY")
            .center(right_center_x, right_center_y)
            .rect(pad, pad)
            .extrude(H)
        )
    
        result = result.union(right_pad)
    
        # --- Debug: Step 3 ---
        _print_state("Step 3 - Add right pad (union)", result)
        bb3 = result.val().BoundingBox()
        expected_xlen3 = outer_w + 2.0 * overlap    # extends left and right by overlap
        expected_ylen3 = outer_h + overlap          # extends only downward by overlap
        print(f"[Step 3 - Add right pad (union)] Expected xlen: {expected_xlen3:.3f} (outer_w + 2*overlap)")
        print(f"[Step 3 - Add right pad (union)] Expected ylen: {expected_ylen3:.3f} (outer_h + overlap)")
        ok3 = abs(bb3.xlen - expected_xlen3) < 1e-6 and abs(bb3.ylen - expected_ylen3) < 1e-6 and abs(bb3.zlen - H) < 1e-6
        print(f"[Step 3 - Add right pad (union)] {'PASS' if ok3 else 'MISMATCH: bbox not matching expected after right pad'}")
    
        # ---------------- Final object verification ----------------
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.zlen - H) < TOL, f"Expected height (Z) {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Expected zmin 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Expected zmax {H}, got {bb.zmax}"
    
        exp_xlen = outer_w + 2.0 * overlap
        exp_ylen = outer_h + overlap
        assert abs(bb.xlen - exp_xlen) < TOL, f"Expected overall xlen {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Expected overall ylen {exp_ylen}, got {bb.ylen}"
    
        # Symmetry about Y axis -> COM.x ~ 0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Expected COM.x ~ 0 due to left/right symmetry, got {com.x}"
    
        # Volume sanity bounds: union increases volume but overlap prevents full addition of both pad volumes
        pad_vol = pad * pad * H
        vol = solid.Volume()
        assert vol > u_expected_vol, f"Expected final volume > U volume {u_expected_vol}, got {vol}"
        assert vol < (u_expected_vol + 2 * pad_vol), (
            f"Expected final volume < U + 2 pads volume {u_expected_vol + 2*pad_vol}, got {vol}"
        )
    
        # No holes expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces (no holes), got {cyl_faces}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00300037/gpt_generated.stl')
