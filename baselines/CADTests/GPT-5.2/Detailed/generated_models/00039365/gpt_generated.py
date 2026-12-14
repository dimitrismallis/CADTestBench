import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        pts = [(0.6147, 0.0), (1.500795, 0.0), (0.886095, 0.354438), (0.0, 0.354438)]
        height = 0.425326
    
        hole_w = 0.306589
        hole_h = 0.25874
    
        # --- Step 1: Sketch parallelogram and extrude ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(height)
        )
    
        # --- Step 2: Centered rectangular through-cut on the top face ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(hole_w, hole_h)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall bounds from given points and extrusion height
        exp_xlen = 1.500795 - 0.0
        exp_ylen = 0.354438 - 0.0
        exp_zlen = height
    
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        # Base area (shoelace) and expected volume after rectangular through-cut
        area2 = 0.0
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            area2 += x1 * y2 - x2 * y1
        base_area = abs(area2) / 2.0
        base_vol = base_area * height
        hole_vol = (hole_w * hole_h) * height
        exp_vol = base_vol - hole_vol
    
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-2, (
            f"Volume: expected ~{exp_vol}, got {actual_vol}"
        )
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Planar faces: 6 outer + 4 inner (rectangular hole walls) = 10
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar faces: expected 10, got {plane_faces}"
    
        # Containment checks at mid-height
        zmid = bb.zmin + bb.zlen / 2.0
        com = cq.Shape.centerOfMass(solid)
    
        # Hole center should be void
        assert not solid.isInside((com.x, com.y, zmid), tolerance=1e-6), (
            "Hole containment: expected point at hole center to be outside (void), but it is inside."
        )
    
        # Point in wall should be inside.
        # Use COM.x (inside polygon), and shift in +Y beyond half hole height to avoid the centered hole.
        wall_y = com.y + (hole_h / 2.0) + 0.02
        # Clamp slightly below top boundary to avoid being outside the parallelogram near the edge
        wall_y = min(wall_y, bb.ymax - 0.02)
        inside_wall_pt = (com.x, wall_y, zmid)
        assert solid.isInside(inside_wall_pt, tolerance=1e-6), (
            f"Wall containment: expected point {inside_wall_pt} to be inside solid, but it is outside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00039365/gpt_generated.stl')
