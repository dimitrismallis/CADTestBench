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
        # --- Parameters (units as given) ---
        L = 1.48234
        W = 0.413495
        H = 0.039009
    
        # Right cutout
        r_len = 0.147465
        r_wid = 0.183609
        r_from_right = 0.115044  # offset from right outer edge to cutout's right edge
    
        # Left cutout
        l_len = 0.320737
        l_wid = 0.187173
        l_from_left = 0.101171   # offset from left outer edge to cutout's left edge
    
        # Final translations
        dx = 0.008832
        dz = H / 2.0  # shift up half-height so bottom sits on Z=0
    
        # --- Step 1: Base 2D rectangle on XY (centered) ---
        base = cq.Workplane("XY").rect(L, W)
    
        # --- Step 2: Add left and right rectangular cutouts (as inner wires) ---
        r_center_x = (L / 2.0) - r_from_right - (r_len / 2.0)
        l_center_x = (-L / 2.0) + l_from_left + (l_len / 2.0)
    
        sketch = (
            base
            .moveTo(l_center_x, 0).rect(l_len, l_wid)
            .moveTo(r_center_x, 0).rect(r_len, r_wid)
        )
    
        # --- Step 3: Extrude to specified height ---
        # both=True extrudes in +/- directions, so use H/2 to get total thickness H
        result = sketch.extrude(H / 2.0, both=True)
    
        # --- Step 4: Apply final translations ---
        result = result.translate((dx, 0, dz))
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents should match base L, W, H
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Z placement: after centered extrude and +H/2 translation, z range should be [0, H]
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Z max: expected {H}, got {bb.zmax}"
    
        # X placement: centered at dx
        x_center = (bb.xmin + bb.xmax) / 2.0
        assert abs(x_center - dx) < TOL, f"X center: expected {dx}, got {x_center}"
    
        # Volume check: plate volume minus two through-cut volumes
        plate_vol = L * W * H
        cut_vol = (l_len * l_wid + r_len * r_wid) * H
        expected_vol = plate_vol - cut_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Only planar faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        assert result.faces("%Plane").size() >= 6, (
            f"Planar faces count: expected at least 6, got {result.faces('%Plane').size()}"
        )
    
        # Cutouts presence: void at cutout centers
        mid_z = H / 2.0
        l_pt = (dx + l_center_x, 0.0, mid_z)
        r_pt = (dx + r_center_x, 0.0, mid_z)
        assert not solid.isInside(l_pt, tolerance=1e-7), f"Left cutout: expected void at {l_pt}"
        assert not solid.isInside(r_pt, tolerance=1e-7), f"Right cutout: expected void at {r_pt}"
    
        # Solid presence: a point away from cutouts should be inside
        safe_pt = (dx + 0.0, (W / 2.0) - 0.01, mid_z)
        assert solid.isInside(safe_pt, tolerance=1e-7), f"Body: expected solid at {safe_pt}"
    
        # Edge-offset checks
        right_outer_x = dx + L / 2.0
        r_right_edge_x = dx + (r_center_x + r_len / 2.0)
        r_offset = right_outer_x - r_right_edge_x
        assert abs(r_offset - r_from_right) < TOL, (
            f"Right cutout offset from right edge: expected {r_from_right}, got {r_offset}"
        )
    
        left_outer_x = dx - L / 2.0
        l_left_edge_x = dx + (l_center_x - l_len / 2.0)
        l_offset = l_left_edge_x - left_outer_x
        assert abs(l_offset - l_from_left) < TOL, (
            f"Left cutout offset from left edge: expected {l_from_left}, got {l_offset}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00999126/gpt_generated.stl')
