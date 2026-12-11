import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _wp_stats(tag: str, wp: cq.Workplane, expected_dims=None):
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = shape.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
    
        print(f"[{tag}] Solids on stack: {solids}")
        print(
            f"[{tag}] BoundingBox (x,y,z): "
            f"{bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f}  "
            f"(xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, "
            f"ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, "
            f"zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
        )
        print(f"[{tag}] Volume: {vol:.3f}")
        print(f"[{tag}] Faces: {faces}, Edges: {edges}")
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen - ex) < 1e-3) and (abs(bb.ylen - ey) < 1e-3) and (abs(bb.zlen - ez) < 1e-3)
            print(f"[{tag}] Expected dims (x,y,z): {ex:.3f}, {ey:.3f}, {ez:.3f}")
            print(f"[{tag}] {'PASS' if ok else 'MISMATCH: bounding box dims differ from expected'}")
    
    
    def _interval_overlap(a0, a1, b0, b1) -> float:
        """Length of overlap between [a0,a1] and [b0,b1]."""
        return max(0.0, min(a1, b1) - max(a0, b0))
    
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 80.0   # large rectangle X length in XY sketch
        W = 50.0   # large rectangle Y width  in XY sketch
        T1 = 6.0   # door thickness (+Z)
    
        # Smaller rectangle approximately half length/width (in YZ sketch: Y by Z)
        l = L / 2.0  # along Z in YZ plane
        w = W / 2.0  # along Y in YZ plane
    
        # Smaller extrusion almost twice the first
        T2 = 11.0  # ~2*T1=12
    
        # --- Step 1: Door in XY plane, extruded +Z ---
        door = cq.Workplane("XY").rect(L, W).extrude(T1)
    
        # --- Debug: Step 1 ---
        _wp_stats("Step 1 - Door (XY rect extrude +Z)", door, expected_dims=(L, W, T1))
        expected_vol_door = L * W * T1
        print(f"[Step 1 - Door (XY rect extrude +Z)] Expected volume: {expected_vol_door:.3f}")
        print(
            f"[Step 1 - Door (XY rect extrude +Z)] "
            f"{'PASS' if abs(door.val().Volume() - expected_vol_door) / expected_vol_door < 1e-6 else 'MISMATCH: volume'}"
        )
    
        # --- Step 2: Hinge leaf in YZ plane, extruded +X ---
        hinge_local = cq.Workplane("YZ").rect(w, l).extrude(T2)
    
        # --- Debug: Step 2 ---
        _wp_stats("Step 2 - Hinge (YZ rect extrude +X)", hinge_local, expected_dims=(T2, w, l))
        expected_vol_hinge = T2 * w * l
        print(f"[Step 2 - Hinge (YZ rect extrude +X)] Expected volume: {expected_vol_hinge:.3f}")
        print(
            f"[Step 2 - Hinge (YZ rect extrude +X)] "
            f"{'PASS' if abs(hinge_local.val().Volume() - expected_vol_hinge) / expected_vol_hinge < 1e-6 else 'MISMATCH: volume'}"
        )
    
        # --- Step 3: Translate hinge so its base plane (x=0) sits on door side at x=+T1/2 ---
        hinge = hinge_local.translate((T1 / 2.0, 0, 0))
    
        # --- Debug: Step 3 ---
        bb_h = hinge.val().BoundingBox()
        print("[Step 3 - Position hinge] Target: hinge xmin == +T1/2 (base plane aligned to door edge)")
        print(f"[Step 3 - Position hinge] Actual hinge xmin: {bb_h.xmin:.3f}, expected: {(T1/2.0):.3f}")
        print(
            f"[Step 3 - Position hinge] "
            f"{'PASS' if abs(bb_h.xmin - (T1/2.0)) < 1e-6 else 'MISMATCH: hinge not aligned'}"
        )
    
        # --- Step 4: Union into final ---
        result = door.union(hinge)
    
        # --- Debug: Step 4 ---
        _wp_stats("Step 4 - Union (final)", result)
        print(f"[Step 4 - Union (final)] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 4 - Union (final)] {'PASS' if result.faces('%Cylinder').size()==0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents (from construction)
        exp_xmin = -L / 2.0
        exp_xmax = max(L / 2.0, (T1 / 2.0) + T2)
        exp_ymin = -W / 2.0
        exp_ymax = W / 2.0
        exp_zmin = -l / 2.0
        exp_zmax = max(T1, l / 2.0)
    
        assert abs(bb.xmin - exp_xmin) < 1e-6, f"xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - exp_xmax) < 1e-6, f"xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - exp_ymin) < 1e-6, f"ymin: expected {exp_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - exp_ymax) < 1e-6, f"ymax: expected {exp_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - exp_zmin) < 1e-6, f"zmin: expected {exp_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - exp_zmax) < 1e-6, f"zmax: expected {exp_zmax}, got {bb.zmax}"
    
        # Compute expected union volume = Vdoor + Vhinge - Voverlap using interval intersection
        bb_d = door.val().BoundingBox()
        bb_h2 = hinge.val().BoundingBox()
    
        x_ol = _interval_overlap(bb_d.xmin, bb_d.xmax, bb_h2.xmin, bb_h2.xmax)
        y_ol = _interval_overlap(bb_d.ymin, bb_d.ymax, bb_h2.ymin, bb_h2.ymax)
        z_ol = _interval_overlap(bb_d.zmin, bb_d.zmax, bb_h2.zmin, bb_h2.zmax)
        overlap_vol = x_ol * y_ol * z_ol
    
        expected_total_vol = expected_vol_door + expected_vol_hinge - overlap_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 1e-6, (
            f"Volume: expected {expected_total_vol:.6f}, got {actual_vol:.6f}, "
            f"rel_err={rel_err:.2e} (overlap={overlap_vol:.6f} from x={x_ol:.6f},y={y_ol:.6f},z={z_ol:.6f})"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Sanity: no cylinders, only planar faces expected
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
        assert result.faces().size() >= 6, f"Expected >=6 faces, got {result.faces().size()}"
    
        # Thickness relationship check
        ratio = T2 / T1
        assert 1.7 <= ratio <= 2.1, f"Expected T2/T1 ~ 2, got {ratio:.3f} (T2={T2}, T1={T1})"
    
        # Size relationship check: smaller rectangle half-ish of larger (in its own plane)
        assert abs(l - L / 2.0) < 1e-9 and abs(w - W / 2.0) < 1e-9, (
            f"Expected hinge dims (l,w)=({L/2},{W/2}), got ({l},{w})"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00524912/gpt_generated.stl')
