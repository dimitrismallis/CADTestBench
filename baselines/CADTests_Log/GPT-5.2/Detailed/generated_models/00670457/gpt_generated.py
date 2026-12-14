import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen), (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    
    def create_cad() -> cq.Workplane:
        # Given dimensions (units as provided)
        rect_short = 0.051687   # shorter edge of rectangle
        rect_long  = 0.120604   # longer edge of rectangle
        height = 0.75
    
        # Trapezium parameters (not fully specified; choose explicit values)
        trap_height = 0.030
        trap_top = 0.030        # top edge length parallel to base; centered => isosceles
    
        # Rectangle centered at origin
        x_left = -rect_long / 2
        x_right = rect_long / 2
        yb = rect_short / 2
        yt = trap_top / 2
    
        # --- Step 1: Rectangle (Sketch API) ---
        sk_rect = cq.Sketch().rect(rect_long, rect_short)  # centered at origin
    
        step1_dbg = cq.Workplane("XY").placeSketch(sk_rect).extrude(0.001, combine=False)
    
        # --- Debug: Step 1 ---
        s1 = step1_dbg.val()
        bb1, lens1, ext1 = _bb_info(s1)
        print(f"[Step 1 - Rectangle] BB lens: x={lens1[0]:.6f}, y={lens1[1]:.6f}, z={lens1[2]:.6f}")
        print(f"[Step 1 - Rectangle] Expected: x={rect_long:.6f}, y={rect_short:.6f}, z~0.001000")
        print(f"[Step 1 - Rectangle] Volume: {s1.Volume():.12f} (expected ~{rect_long*rect_short*0.001:.12f})")
        print(f"[Step 1 - Rectangle] Faces: {step1_dbg.faces().size()} (expected 6)")
        ok1 = abs(lens1[0] - rect_long) < 1e-6 and abs(lens1[1] - rect_short) < 1e-6
        print(f"[Step 1 - Rectangle] {'PASS' if ok1 else 'MISMATCH: rectangle dims'}")
    
        # --- Step 2: Add trapezium attached to the rectangle short edge at x=x_right ---
        # Define trapezium points explicitly (clockwise). This is an isosceles trapezium since top is centered on y=0.
        trap_pts = [(x_right, -yb), (x_right + trap_height, -yt), (x_right + trap_height, yt), (x_right, yb)]
        sk_trap = cq.Sketch().polygon(trap_pts)
    
        sk_combined = cq.Sketch().rect(rect_long, rect_short).face(sk_trap, mode="a")
    
        step2_dbg = cq.Workplane("XY").placeSketch(sk_combined).extrude(0.001, combine=False)
    
        # --- Debug: Step 2 ---
        s2 = step2_dbg.val()
        bb2, lens2, ext2 = _bb_info(s2)
        expected_xmin = x_left
        expected_xmax = x_right + trap_height
        print(f"[Step 2 - Combined profile] BB extents: xmin={ext2[0]:.6f}, xmax={ext2[1]:.6f}, ymin={ext2[2]:.6f}, ymax={ext2[3]:.6f}, zlen={lens2[2]:.6f}")
        print(f"[Step 2 - Combined profile] Expected xmin={expected_xmin:.6f}, xmax={expected_xmax:.6f}, ylen={rect_short:.6f}")
        print(f"[Step 2 - Combined profile] Faces: {step2_dbg.faces().size()} (expected 6 for a single prism)")
        ok2 = (abs(ext2[0] - expected_xmin) < 1e-6 and abs(ext2[1] - expected_xmax) < 1e-6 and abs(lens2[1] - rect_short) < 1e-6)
        print(f"[Step 2 - Combined profile] {'PASS' if ok2 else 'MISMATCH: combined extents'}")
    
        # --- Step 3: Extrude combined sketch to final height ---
        result = cq.Workplane("XY").placeSketch(sk_combined).extrude(height)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3, lens3, ext3 = _bb_info(s3)
        print(f"[Step 3 - Final extrusion] BB lens: x={lens3[0]:.6f}, y={lens3[1]:.6f}, z={lens3[2]:.6f}")
        print(f"[Step 3 - Final extrusion] Expected: z={height:.6f}, xmin={expected_xmin:.6f}, xmax={expected_xmax:.6f}")
        print(f"[Step 3 - Final extrusion] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 3 - Final extrusion] Faces: {result.faces().size()}")
        ok3 = (abs(lens3[2] - height) < 1e-6 and abs(ext3[0] - expected_xmin) < 1e-6 and abs(ext3[1] - expected_xmax) < 1e-6)
        print(f"[Step 3 - Final extrusion] {'PASS' if ok3 else 'MISMATCH: final extents/height'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
        assert abs(bb.ylen - rect_short) < TOL, f"Overall Y: expected {rect_short}, got {bb.ylen}"
        assert abs(bb.xmin - expected_xmin) < TOL, f"Xmin: expected {expected_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - expected_xmax) < TOL, f"Xmax: expected {expected_xmax}, got {bb.xmax}"
    
        # Volume check: (rectangle area + trapezium area) * height
        base = rect_short
        top = trap_top
        expected_area = rect_long * rect_short + trap_height * (base + top) / 2.0
        expected_vol = expected_area * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol else 0.0
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Extruded polygon => all faces planar
        planar = result.faces("%Plane").size()
        total = result.faces().size()
        assert planar == total, f"Planar faces: expected {total}, got planar={planar}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670457/gpt_generated.stl')
