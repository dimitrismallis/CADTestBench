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
        # Units: user gave meters; CadQuery uses mm by default.
        m_to_mm = 1000.0
    
        stem_len_y = 0.9 * m_to_mm      # 900
        stem_w_x   = 0.0135 * m_to_mm   # 13.5
        stem_thk_z = 0.036 * m_to_mm    # 36
    
        bar_len_x  = 0.24 * m_to_mm     # 240
        bar_w_y    = stem_w_x           # 13.5
        bar_thk_z  = stem_thk_z         # 36
    
        # Bar center 0.15 m below the top of the stem
        offset_from_top = 0.15 * m_to_mm
        bar_center_y = (stem_len_y / 2.0) - offset_from_top  # 300
    
        # --- Step 1: Stem (vertical rectangle extruded) ---
        stem = cq.Workplane("XY").rect(stem_w_x, stem_len_y).extrude(stem_thk_z)
    
        # --- Step 2: Top bar (horizontal rectangle extruded) ---
        bar = (
            cq.Workplane("XY", origin=(0, bar_center_y, 0))
            .rect(bar_len_x, bar_w_y)
            .extrude(bar_thk_z)
        )
    
        # --- Step 3: Union into T-shape ---
        result = stem.union(bar)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - bar_len_x) < TOL, f"Overall X: expected {bar_len_x}, got {bb.xlen}"
        assert abs(bb.ylen - stem_len_y) < TOL, f"Overall Y: expected {stem_len_y}, got {bb.ylen}"
        assert abs(bb.zlen - stem_thk_z) < TOL, f"Overall Z: expected {stem_thk_z}, got {bb.zlen}"
    
        # Volume (inclusion-exclusion)
        v_stem = stem_w_x * stem_len_y * stem_thk_z
        v_bar = bar_len_x * bar_w_y * bar_thk_z
        v_overlap = stem_w_x * bar_w_y * stem_thk_z
        v_expected = v_stem + v_bar - v_overlap
        v_actual = solid.Volume()
        assert abs(v_actual - v_expected) / v_expected < 1e-7, f"Volume: expected {v_expected}, got {v_actual}"
    
        # Center of mass: (V1*C1 + V2*C2 - Vo*Co)/V
        y_expected = (v_stem * 0.0 + v_bar * bar_center_y - v_overlap * bar_center_y) / v_expected
        c = solid.Center()
        assert abs(c.x - 0.0) < 0.1, f"Center X: expected ~0, got {c.x}"
        assert abs(c.y - y_expected) < 0.1, f"Center Y: expected ~{y_expected}, got {c.y}"
        assert abs(c.z - (stem_thk_z / 2.0)) < 0.1, f"Center Z: expected ~{stem_thk_z/2.0}, got {c.z}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face type sanity: should be all planar faces (no rounds)
        n_faces_total = result.faces().size()
        n_faces_plane = result.faces("%Plane").size()
        n_faces_cyl = result.faces("%Cylinder").size()
        assert n_faces_cyl == 0, f"Cylindrical faces: expected 0, got {n_faces_cyl}"
        assert n_faces_plane == n_faces_total, (
            f"All faces planar: expected plane==total, got plane={n_faces_plane}, total={n_faces_total}"
        )
        # Boolean union may or may not merge coplanar faces; accept typical outcomes.
        assert 12 <= n_faces_total <= 14, f"Total planar face count: expected 12..14, got {n_faces_total}"
    
        # Bar existence: line along X at bar_center_y intersects two outer faces
        faces_hit = solid.facesIntersectedByLine((0, bar_center_y, stem_thk_z / 2.0), (1, 0, 0))
        assert len(faces_hit) == 2, f"Line intersection through bar: expected 2 faces, got {len(faces_hit)}"
    
        # Ensure bar is near top: point at large x is inside at bar_center_y, outside at very top y
        eps = 0.1
        inside_pt = (bar_len_x / 2.0 - eps, bar_center_y, stem_thk_z / 2.0)
        outside_pt = (bar_len_x / 2.0 - eps, stem_len_y / 2.0 - eps, stem_thk_z / 2.0)
        assert solid.isInside(inside_pt, tolerance=1e-6), (
            f"Containment: expected point {inside_pt} inside (bar exists), but it is outside"
        )
        assert not solid.isInside(outside_pt, tolerance=1e-6), (
            f"Containment: expected point {outside_pt} outside (no bar at very top), but it is inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998300/gpt_generated.stl')
