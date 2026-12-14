import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given, treated as mm by CadQuery) ---
        L = 0.75
        W = 0.340821
        H = 0.031444
        right_margin = 0.16366
        left_margin = 0.117823
        off = 0.047166
    
        # --- Step 1: Outer trapezoid sketch on XY plane (Y centered, X from 0..L) ---
        p0 = (0.0, -W / 2)  # bottom-left
        p1 = (L, -W / 2)    # bottom-right
        p2 = (L - right_margin, W / 2)  # top-right
        p3 = (left_margin, W / 2)       # top-left
    
        outer = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .lineTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .close()
            .extrude(H)
        )
    
        # --- Step 2: Inner trapezoid cutter solid (offset inward by off) on same plane ---
        i0 = (0.0 + off, -W / 2 + off)  # inner bottom-left
        i1 = (L - off, -W / 2 + off)    # inner bottom-right
        i2 = (L - right_margin - off, W / 2 - off)  # inner top-right
        i3 = (left_margin + off, W / 2 - off)       # inner top-left
    
        cutter = (
            cq.Workplane("XY")
            .moveTo(*i0)
            .lineTo(*i1)
            .lineTo(*i2)
            .lineTo(*i3)
            .close()
            .extrude(H)
        )
    
        # --- Step 3: Subtract cutter to create through-hole ---
        result = outer.cut(cutter)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size should match the outer prism extents
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Verify Y extents are centered around 0 (this is the intended centering in the sketch)
        assert abs(bb.ymin - (-W / 2)) < TOL, f"BoundingBox ymin: expected {-W/2}, got {bb.ymin}"
        assert abs(bb.ymax - (W / 2)) < TOL, f"BoundingBox ymax: expected {W/2}, got {bb.ymax}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Face type sanity: planar faces should exist; cylindrical faces should be zero (no round holes)
        assert result.faces("%Plane").size() >= 1, f"Planar face count: expected >=1, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check: volume = (outer trapezoid area - inner trapezoid area) * H
        outer_top = L - left_margin - right_margin
        outer_area = (L + outer_top) * 0.5 * W
    
        inner_bottom = L - 2 * off
        inner_top = (L - left_margin - right_margin) - 2 * off
        inner_height_y = W - 2 * off
        inner_area = (inner_bottom + inner_top) * 0.5 * inner_height_y
    
        expected_vol = (outer_area - inner_area) * H
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 2e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # There should be exactly 2 horizontal faces (top and bottom), each planar and parallel to XY (|Z)
        assert result.faces("|Z").size() == 2, f"Horizontal (|Z) faces: expected 2 (top+bottom), got {result.faces('|Z').size()}"
    
        # Top face should have 2 wires (outer boundary + hole boundary)
        top = result.faces(">Z").val()
        top_wire_count = cq.Workplane(obj=top).wires().size()
        assert top_wire_count == 2, f"Top face wire count: expected 2 (outer + inner hole), got {top_wire_count}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00985482/gpt_generated.stl')
