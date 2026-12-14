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
        # --- Parameters ---
        outer_len = 1.5
        outer_wid = 1.5
        pad = 0.17649
        height = 0.00265
    
        inner_len = outer_len - 2 * pad
        inner_wid = outer_wid - 2 * pad
        assert inner_len > 0 and inner_wid > 0, "Padding too large; inner dimensions must be positive"
    
        # --- Step 1: Create outer square plate as a prism ---
        result = cq.Workplane("XY").rect(outer_len, outer_wid).extrude(height)
    
        # --- Step 2: Cut inner square opening through the full height to make a frame ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(inner_len, inner_wid)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-6  # small units; keep tight tolerance
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_len) < TOL, f"Overall X: expected {outer_len}, got {bb.xlen}"
        assert abs(bb.ylen - outer_wid) < TOL, f"Overall Y: expected {outer_wid}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Centering / symmetry
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected (0,0), got ({c.x},{c.y})"
        assert abs(c.z - height / 2) < TOL, f"Center Z: expected {height/2}, got {c.z}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - height / 2) < TOL, f"COM Z: expected {height/2}, got {com.z}"
    
        # Volume check: outer prism minus inner prism
        expected_vol = (outer_len * outer_wid - inner_len * inner_wid) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-6), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology sanity checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # All faces should be planar for this prismatic frame
        n_faces = result.faces().size()
        n_plane = result.faces("%Plane").size()
        assert n_plane == n_faces, f"Planar faces: expected all {n_faces}, got {n_plane}"
    
        # Expected face count: 2 (top/bottom) + 4 outer sides + 4 inner sides = 10
        assert n_faces == 10, f"Face count: expected 10, got {n_faces}"
    
        # Vertical faces: outer (4) + inner (4) = 8 faces perpendicular to Z
        n_perp_z = result.faces("#Z").size()
        assert n_perp_z == 8, f"Faces #Z: expected 8 vertical faces, got {n_perp_z}"
    
        # Horizontal faces parallel to XY (top + bottom): 2
        n_par_z = result.faces("|Z").size()
        assert n_par_z == 2, f"Faces |Z: expected 2 (top/bottom), got {n_par_z}"
    
        # Containment checks: point in frame material should be inside; point in hole should be outside
        # Choose a point along +X axis, within frame thickness
        inside_pt = (outer_len / 2 - pad / 2, 0, height / 2)
        assert solid.isInside(inside_pt, tolerance=1e-9), f"Containment: expected inside at {inside_pt}"
    
        hole_pt = (0, 0, height / 2)
        assert not solid.isInside(hole_pt, tolerance=1e-9), f"Containment: expected hole (outside) at {hole_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00038614/gpt_generated.stl')
