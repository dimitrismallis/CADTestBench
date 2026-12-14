import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen), (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (user "units" used directly) ---
        horiz_len = 0.024896
        vert_curve_len = 0.752339
        extrude_depth = 0.018672
    
        # Chosen thickness to make a closed profile from an open path
        leg_thickness = 0.030
    
        # Straight continuation after curved section
        straight_extension = 0.120
    
        # Curvature control
        x0 = horiz_len
        y0 = 0.0
        y1 = vert_curve_len
    
        # --- Step 1: Create 2D L-shaped centerline path (open wire) ---
        wp_path = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(horiz_len, 0)
            .spline(
                [
                    (x0 + 0.050, y1 * 0.40),
                    (x0 - 0.010, y1),
                ],
                includeCurrent=True
            )
            .lineTo(x0 - 0.010, y1 + straight_extension)
        )
    
        # --- Debug: Step 1 ---
        try:
            w = wp_path.wire().val()
            bb, lens, _ = _bb_info(w)
            edge_cnt = cq.Workplane(obj=w).edges().size()
            print(f"[Step 1 - Path wire] BB lens (x,y,z) = ({lens[0]:.6f}, {lens[1]:.6f}, {lens[2]:.6f})")
            print(f"[Step 1 - Path wire] Extents xmin/xmax=({bb.xmin:.6f},{bb.xmax:.6f}) ymin/ymax=({bb.ymin:.6f},{bb.ymax:.6f})")
            print(f"[Step 1 - Path wire] Edges in wire: {edge_cnt} (expected >= 3)")
            print(f"[Step 1 - Path wire] PASS? {edge_cnt >= 3 and lens[1] > (vert_curve_len + straight_extension - 1e-6)}")
        except Exception as e:
            print(f"[Step 1 - Path wire] MISMATCH/ERROR extracting wire: {e}")
    
        # --- Step 2: Offset the open path into a closed profile wire ---
        wp_profile = wp_path.offset2D(leg_thickness / 2.0, kind="arc")
    
        # --- Debug: Step 2 ---
        try:
            wires_count = wp_profile.wires().size()
            w2 = wp_profile.wire().val()
            bb2, lens2, _ = _bb_info(w2)
            print(f"[Step 2 - Offset profile] Wires selected: {wires_count} (expected: 1 closed wire)")
            print(f"[Step 2 - Offset profile] Wire BB lens (x,y,z) = ({lens2[0]:.6f}, {lens2[1]:.6f}, {lens2[2]:.6f})")
            print(f"[Step 2 - Offset profile] PASS? {wires_count == 1 and lens2[1] > (vert_curve_len + straight_extension)}")
        except Exception as e:
            print(f"[Step 2 - Offset profile] MISMATCH/ERROR inspecting offset result: {e}")
    
        # --- Step 3: Extrude the profile to form the 3D solid ---
        result = wp_profile.extrude(extrude_depth)
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb3, lens3, _ = _bb_info(solid)
        print(f"[Step 3 - Extrude] BB lens (x,y,z) = ({lens3[0]:.6f}, {lens3[1]:.6f}, {lens3[2]:.6f}) expected z≈{extrude_depth:.6f}")
        print(f"[Step 3 - Extrude] Volume = {solid.Volume():.9f}")
        print(f"[Step 3 - Extrude] Faces total: {result.faces().size()} (expected >= 6)")
        print(f"[Step 3 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected >= 2)")
        print(f"[Step 3 - Extrude] PASS? {abs(lens3[2] - extrude_depth) < 1e-6 and result.solids().size() == 1}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Solid existence
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        solid = result.val()
        bb, lens, _ = _bb_info(solid)
    
        # Extrude depth
        assert abs(lens[2] - extrude_depth) < TOL, f"Extrude depth: expected {extrude_depth}, got {lens[2]}"
    
        # Overall vertical extent should be approximately (curve length + straight extension) plus thickness effect
        expected_y_min = -leg_thickness / 2.0
        expected_y_max = (vert_curve_len + straight_extension) + leg_thickness / 2.0
        assert bb.ymin <= expected_y_min + 5 * TOL, f"ymin: expected <= {expected_y_min}, got {bb.ymin}"
        assert bb.ymax >= expected_y_max - 5 * TOL, f"ymax: expected >= {expected_y_max}, got {bb.ymax}"
    
        # X span should exceed horiz_len due to curvature + thickness, but remain bounded
        xspan = bb.xmax - bb.xmin
        assert xspan >= horiz_len, f"X span: expected >= {horiz_len}, got {xspan}"
        assert xspan < (horiz_len + 0.20), f"X span: expected < {horiz_len + 0.20}, got {xspan}"
    
        # Face sanity
        assert result.faces().size() >= 6, f"Faces: expected >= 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() >= 2, f"Planar faces: expected >= 2, got {result.faces('%Plane').size()}"
    
        # Volume verification: use measured top-face area * extrude_depth
        top_face = result.faces(">Z").val()
        top_area = top_face.Area()
        expected_vol = top_area * extrude_depth
        actual_vol = solid.Volume()
    
        # This should be quite accurate for a straight extrude (allow small tolerance).
        rel_err = abs(actual_vol - expected_vol) / (expected_vol + 1e-12)
        assert rel_err < 0.02, (
            f"Volume mismatch: expected ~{expected_vol} (top_area {top_area} * depth {extrude_depth}), "
            f"got {actual_vol} (rel_err {rel_err})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00995733/gpt_generated.stl')
