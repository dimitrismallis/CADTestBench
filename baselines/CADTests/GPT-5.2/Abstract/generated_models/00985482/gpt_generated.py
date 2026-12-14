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
        outer_bottom_w = 80.0  # b, along X at y=-h/2
        outer_top_w = 50.0     # a, along X at y=+h/2
        outer_h = 40.0         # h, along Y
        thickness = 20.0       # extrude along +Z from z=0
    
        wall = 6.0
        inner_bottom_w = outer_bottom_w - 2 * wall
        inner_top_w = outer_top_w - 2 * wall
        inner_h = outer_h - 2 * wall
        assert inner_bottom_w > 0 and inner_top_w > 0 and inner_h > 0
    
        # --- Step 1: Outer trapezoid sketch on XY and extrude ---
        outer = (
            cq.Workplane("XY")
            .moveTo(-outer_bottom_w / 2, -outer_h / 2)
            .lineTo( outer_bottom_w / 2, -outer_h / 2)
            .lineTo( outer_top_w / 2,  outer_h / 2)
            .lineTo(-outer_top_w / 2,  outer_h / 2)
            .close()
            .extrude(thickness)  # z from 0 to thickness
        )
    
        # --- Step 2: Inner trapezoid hole cut thru-all ---
        result = (
            outer
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(-inner_bottom_w / 2, -inner_h / 2)
            .lineTo( inner_bottom_w / 2, -inner_h / 2)
            .lineTo( inner_top_w / 2,  inner_h / 2)
            .lineTo(-inner_top_w / 2,  inner_h / 2)
            .close()
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_bottom_w) < TOL, f"Overall X: expected {outer_bottom_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"BB zmax: expected {thickness}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check
        outer_area = (outer_bottom_w + outer_top_w) * outer_h / 2.0
        inner_area = (inner_bottom_w + inner_top_w) * inner_h / 2.0
        expected_vol = (outer_area - inner_area) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # Faces sanity
        assert result.faces(">Z").size() == 1, f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() >= 6, (
            f"Planar faces: expected at least 6 (top,bottom,4 sides), got {result.faces('%Plane').size()}"
        )
    
        # Hole existence: centerline is void
        for z in (0.1, thickness / 2.0, thickness - 0.1):
            assert not solid.isInside((0, 0, z), tolerance=1e-6), (
                f"Center point should be void at z={z}, but isInside returned True"
            )
    
        # Material existence: choose point near bottom outer region
        y_near_bottom = -outer_h / 2 + 1.0
        test_pt = (outer_bottom_w / 2 - 1.0, y_near_bottom, thickness / 2.0)
        assert solid.isInside(test_pt, tolerance=1e-6), (
            f"Expected material near outer bottom side at {test_pt}, but isInside returned False"
        )
    
        # Vertical line intersection: void at center, material at test_pt
        faces_hit_void = solid.facesIntersectedByLine((0, 0, thickness / 2.0), (0, 0, 1))
        assert len(faces_hit_void) == 0, (
            f"Vertical line through hole center should intersect 0 faces, got {len(faces_hit_void)}"
        )
        faces_hit_mat = solid.facesIntersectedByLine(test_pt, (0, 0, 1))
        assert len(faces_hit_mat) == 2, (
            f"Vertical line through solid region should intersect 2 faces (top & bottom), got {len(faces_hit_mat)}"
        )
    
        # Center of mass: X ~ 0 by symmetry; Z should be at mid-thickness; Y computed from composite centroid
        def trapezoid_centroid_y(a_top: float, b_bottom: float, h: float) -> float:
            y_from_bottom = h * (b_bottom + 2.0 * a_top) / (3.0 * (a_top + b_bottom))
            return -h / 2.0 + y_from_bottom
    
        outer_cy = trapezoid_centroid_y(outer_top_w, outer_bottom_w, outer_h)
        inner_cy = trapezoid_centroid_y(inner_top_w, inner_bottom_w, inner_h)
        expected_com_y = (outer_area * outer_cy - inner_area * inner_cy) / (outer_area - inner_area)
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.05, f"COM X: expected ~0, got {com.x}"
        assert abs(com.z - thickness / 2.0) < 0.05, f"COM Z: expected ~{thickness/2.0}, got {com.z}"
        assert abs(com.y - expected_com_y) < 0.05, (
            f"COM Y: expected ~{expected_com_y:.4f}, got {com.y}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00985482/gpt_generated.stl')
