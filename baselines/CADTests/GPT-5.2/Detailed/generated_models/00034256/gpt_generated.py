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
        # --- Parameters (given) ---
        L = 0.75   # base length (X)
        W = 0.30   # U width (Y)
    
        base_h = 0.15
        total_h = 0.45
        extra_h = total_h - base_h
    
        close_extra_w = 0.45
        close_W = W + close_extra_w  # closing rectangle width in Y
    
        # --- Chosen U-channel parameters (not specified; must be reasonable/valid) ---
        wall = 0.06
        mouth_depth = 0.22  # inner cut depth from +Y edge inward
    
        assert wall * 2 < L, "wall too large vs length"
        assert wall * 2 < W, "wall too large vs width"
        assert 0 < mouth_depth < (W - wall), "mouth_depth invalid"
    
        inner_w = L - 2 * wall
        inner_h = mouth_depth
        inner_center_y = (W / 2) - (inner_h / 2)  # so inner cut reaches +Y edge
    
        # --- Step 1: Base footprint as a full rectangle that closes the U opening ---
        base_solid = cq.Workplane("XY").rect(L, close_W).extrude(base_h)
    
        # --- Step 2: Raised U-walls as a 2D sketch (outer minus inner), then extrude from z=base_h ---
        u_sk = (
            cq.Sketch()
            .rect(L, W)  # outer
            .rect(inner_w, inner_h, mode="s").moved(y=inner_center_y)  # inner cut reaching +Y edge
        )
    
        u_walls = cq.Workplane("XY", origin=(0, 0, base_h)).placeSketch(u_sk).extrude(extra_h)
    
        # --- Step 3: Union ---
        result = base_solid.union(u_walls)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - close_W) < TOL, f"Overall Y length: expected {close_W}, got {bb.ylen}"
        assert abs(bb.zlen - total_h) < TOL, f"Overall Z height: expected {total_h}, got {bb.zlen}"
    
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBB X: expected ~0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"CenterOfBB Y: expected ~0, got {cbb.y}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - total_h) < TOL, f"Z max: expected {total_h}, got {bb.zmax}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Void check in raised region (inside the inner opening volume)
        test_pt_void = (0.0, inner_center_y, base_h + extra_h * 0.5)
        assert not solid.isInside(test_pt_void, tolerance=1e-6), (
            f"Channel void: expected point {test_pt_void} to be outside solid, but it is inside"
        )
    
        # Base extension exists beyond U width (in +Y direction) at base height
        y_ext = (W / 2 + close_W / 2) / 2
        test_pt_base = (0.0, y_ext, base_h * 0.5)
        assert solid.isInside(test_pt_base, tolerance=1e-6), (
            f"Base extension: expected point {test_pt_base} to be inside solid, but it is outside"
        )
    
        # A point in that extension at raised height should be outside (since walls only span W in Y)
        test_pt_no_wall = (0.0, y_ext, base_h + extra_h * 0.5)
        assert not solid.isInside(test_pt_no_wall, tolerance=1e-6), (
            f"Raised region extent: expected point {test_pt_no_wall} to be outside solid, but it is inside"
        )
    
        # Volume expectation:
        expected_vol = (L * close_W * base_h) + ((L * W - inner_w * inner_h) * extra_h)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol:.9f}, got {actual_vol:.9f} (rel err {rel_err:.6f})"
        )
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 12, f"Planar faces: expected >=12, got {plane_faces}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00034256/gpt_generated.stl')
