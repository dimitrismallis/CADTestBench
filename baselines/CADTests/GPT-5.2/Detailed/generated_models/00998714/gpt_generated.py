import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        s = 0.929516
        h_extrude = 0.3
        d = (2.0 / 3.0) * s
        r = d / 2.0
    
        # --- Step 1: Compute downward-pointing equilateral triangle vertices in XY ---
        R = s / math.sqrt(3.0)
        angles_deg = [-90.0, 30.0, 150.0]
        tri_pts = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in angles_deg]
        bx, by = min(tri_pts, key=lambda p: p[1])
    
        # Triangle (closed wire)
        tri_wire = cq.Workplane("XY").polyline(tri_pts).close().wire().val()
    
        # --- Step 2: Build semicircle (half-disk) as a closed wire, centered at bottom vertex, bulging upward ---
        semi_wire = (
            cq.Workplane("XY")
            .moveTo(bx - r, by)
            .threePointArc((bx, by + r), (bx + r, by))
            .lineTo(bx - r, by)
            .close()
            .wire()
            .val()
        )
    
        # Use Sketch boolean (subtract semicircle from triangle)
        sk = cq.Sketch().face(tri_wire).face(semi_wire, mode="s")
    
        # --- Step 3: Extrude into 3D ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(h_extrude)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        tri_height = (math.sqrt(3.0) / 2.0) * s
        assert abs(bb.xlen - s) < 5 * TOL, f"Overall X len: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - tri_height) < 5 * TOL, f"Overall Y len: expected {tri_height}, got {bb.ylen}"
        assert abs(bb.zlen - h_extrude) < 5 * TOL, f"Overall Z len: expected {h_extrude}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        tri_area = (math.sqrt(3.0) / 4.0) * s * s
        semi_area = 0.5 * math.pi * r * r
        expected_vol = (tri_area - semi_area) * h_extrude
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (from semicircle cut), got {cyl_faces}"
    
        # Point in removed region should be outside
        test_removed = (bx, by + r * 0.5, h_extrude * 0.5)
        assert not solid.isInside(test_removed, tolerance=1e-6), (
            f"Cutout check: expected point {test_removed} to be outside after cut, but it is inside"
        )
    
        # Point in body should be inside
        test_inside = (0.0, 0.0, h_extrude * 0.5)
        assert solid.isInside(test_inside, tolerance=1e-6), (
            f"Body check: expected point {test_inside} to be inside solid, but it is outside"
        )
    
        # Top and bottom planar faces parallel to XY
        xy_planar = result.faces("%PLANE").faces("|Z").size()
        assert xy_planar == 2, f"Planar faces parallel to XY: expected 2 (top/bottom), got {xy_planar}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00998714/gpt_generated.stl')
