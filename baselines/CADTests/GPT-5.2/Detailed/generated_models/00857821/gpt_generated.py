import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters from prompt ---
        diameter = 0.374906
        height = 0.1875
    
        r = diameter / 2.0
        circle_cx = diameter / 2.0
        circle_cy = diameter * 2.0 - 0.187124
    
        # polygon points
        p0 = (0.0, 0.0)
        p1 = (0.0, diameter)
        p2 = ((diameter * 0.7) + 0.01883 - 0.0001, diameter)
    
        # --- Step 1: Create both 2D profiles as pending wires on the same workplane ---
        # Polygon wire (triangle)
        wp = (
            cq.Workplane("XY")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .close()
        )
    
        # Circle wire (second pending wire)
        wp = wp.center(circle_cx, circle_cy).circle(r)
    
        # --- Step 2: Extrude the profiles ---
        # Note: These two profiles are disjoint in Y, so the result is a compound of 2 solids.
        heart = wp.extrude(height)
    
        # --- Step 3: Translate to center vertically ---
        result = heart.translate((0, 0, -height / 2.0))
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid_or_compound = result.val()
        bb = solid_or_compound.BoundingBox()
    
        # 1) Two solids are expected because the circle and polygon do not intersect (disjoint profiles)
        nsol = result.solids().size()
        assert nsol == 2, f"Solids: expected 2 (disjoint circle+polygon), got {nsol}"
    
        # 2) Z thickness and Z centering
        assert abs(bb.zlen - height) < TOL, f"Overall Z (height): expected {height}, got {bb.zlen}"
        z_center = (bb.zmin + bb.zmax) / 2.0
        assert abs(z_center) < TOL, f"Z center: expected 0.0, got {z_center}"
    
        # 3) Expected X extents:
        # circle spans [0, diameter] due to cx=r; triangle spans [0, p2.x] where p2.x < diameter
        assert abs(bb.xmin - 0.0) < TOL, f"X min: expected 0.0, got {bb.xmin}"
        assert abs(bb.xmax - diameter) < TOL, f"X max: expected {diameter}, got {bb.xmax}"
        assert abs(bb.xlen - diameter) < TOL, f"X length: expected {diameter}, got {bb.xlen}"
    
        # 4) Expected Y extents
        expected_ymin = min(0.0, circle_cy - r)
        expected_ymax = max(diameter, circle_cy + r)
        assert abs(bb.ymin - expected_ymin) < TOL, f"Y min: expected {expected_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax) < TOL, f"Y max: expected {expected_ymax}, got {bb.ymax}"
        assert abs(bb.ylen - (expected_ymax - expected_ymin)) < TOL, (
            f"Y length: expected {expected_ymax - expected_ymin}, got {bb.ylen}"
        )
    
        # 5) Volume check using sum of bottom face areas * height
        bottom_faces = result.faces("<Z").vals()
        assert len(bottom_faces) == 2, f"Bottom faces at <Z: expected 2 (one per solid), got {len(bottom_faces)}"
        base_area_sum = sum(f.Area() for f in bottom_faces)
    
        expected_vol = base_area_sum * height
        actual_vol = solid_or_compound.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol else abs(actual_vol)
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol:.12f} (sum base area {base_area_sum:.12f} * height {height}), "
            f"got {actual_vol:.12f} (rel err {rel_err:.4%})"
        )
    
        # 6) Top and bottom faces should each be 2 (one per solid)
        assert result.faces(">Z").size() == 2, f"Top faces at >Z: expected 2, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 2, f"Bottom faces at <Z: expected 2, got {result.faces('<Z').size()}"
    
        # 7) Cylindrical face(s) exist from the circle extrusion
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1, got {cyl_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00857821/gpt_generated.stl')
