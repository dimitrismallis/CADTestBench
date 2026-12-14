import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        base_x = 1.1056
        base_y = 1.22951
    
        tab_len = 1.76342          # tab length (along X)
        tab_w = 0.368852           # tab width (given)
        tab_h = 2 * tab_w          # interpret as tab Y-extent
    
        extrude_z = 0.122951
    
        # --- Step 1: Create closed top profile (single planar face) ---
        # Tabs are centered on y=0 and attached to the base left/right edges.
        left_tab_center_x = -base_x / 2 - tab_len / 2
        right_tab_center_x = base_x / 2 + tab_len / 2
    
        # Use moveTo (absolute in current workplane coordinates) so each rectangle is placed correctly
        profile = (
            cq.Workplane("XY")
            .moveTo(0, 0).rect(base_x, base_y)
            .moveTo(left_tab_center_x, 0).rect(tab_len, tab_h)
            .moveTo(right_tab_center_x, 0).rect(tab_len, tab_h)
            .combine()
        )
    
        # --- Step 2: Extrude the full sketch to depth ---
        result = profile.extrude(extrude_z)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = base_x + 2 * tab_len
        expected_y = max(base_y, tab_h)
        expected_z = extrude_z
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Centering and Z-span
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2}"
        assert abs((bb.ymin + bb.ymax) / 2) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_z) < TOL, f"Z max: expected {extrude_z}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: tabs meet the base at an edge (no overlap), so areas add.
        base_area = base_x * base_y
        tab_area = tab_len * tab_h
        expected_area = base_area + 2 * tab_area
        expected_vol = expected_area * extrude_z
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Pure extrusion of planar profile => all faces planar
        planar_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert total_faces == planar_faces, f"Faces: expected all planar; total {total_faces}, planar {planar_faces}"
    
        # Expected face count: 2 caps + side faces equal to outer perimeter edge count (12) => 14
        assert total_faces == 14, f"Face count: expected 14 (2 caps + 12 sides), got {total_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997065/gpt_generated.stl')
