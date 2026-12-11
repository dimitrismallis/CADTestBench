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
        # --- Parameters (mm) ---
        length = 200.0   # X
        width  = 40.0    # Y (outer)
        height = 30.0    # Z (outer)
        wall   = 3.0     # uniform wall thickness
    
        assert 2 * wall < width and 2 * wall < height, "Wall thickness too large for given outer dimensions"
    
        inner_w = width - 2 * wall
        inner_h = height - 2 * wall
    
        # --- Step 1: Outer rectangular solid (centered on origin) ---
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Step 2: Cut inner void through the full length to form a rectangular pipe ---
        # Use slightly longer cutter to guarantee through-cut.
        cutter = cq.Workplane("XY").box(length + 2.0, inner_w, inner_h, centered=True)
        result = result.cut(cutter)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"Overall length (X): expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width)  < TOL, f"Overall width (Y): expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall height (Z): expected {height}, got {bb.zlen}"
    
        # Centered at origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x:.4f},{c.y:.4f},{c.z:.4f})"
        )
    
        # Volume check (outer box minus inner void prism of same length)
        expected_vol = (length * width * height) - (length * inner_w * inner_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face counts / topology sanity:
        # For a tube created by subtracting a box, the two end faces are typically single planar faces
        # each with an inner loop (ring face), so total planar faces often = 10:
        # - 4 outer side faces
        # - 4 inner side faces
        # - 2 end ring faces (each end is one planar face with a hole)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar faces: expected 10, got {planar_faces}"
    
        # There should be exactly 2 planar end faces perpendicular to X (one at each end)
        end_faces = result.faces("|X").size()
        assert end_faces == 2, f"End faces (|X): expected 2, got {end_faces}"
    
        # Side faces are perpendicular to X axis (normals along +/-Y or +/-Z): should be 8 (4 outer + 4 inner)
        side_faces = result.faces("#X").size()
        assert side_faces == 8, f"Side faces (#X): expected 8 (4 outer + 4 inner), got {side_faces}"
    
        # Hollow/material checks using point containment
        assert solid.isInside((0, 0, 0), tolerance=1e-6) is False, (
            "Hollow check: expected center point (0,0,0) to be void (not inside solid), but it is inside"
        )
        assert solid.isInside((0, width/2 - wall/2, 0), tolerance=1e-6) is True, (
            "Wall check: expected point in side wall to be inside solid, but it is not"
        )
        assert solid.isInside((0, width, 0), tolerance=1e-6) is False, (
            "Outside check: expected outside point to be not inside solid, but it is inside"
        )
    
        # Ensure the tube is open along X: a line along X through the center void should intersect 0 faces
        intersect_faces = solid.facesIntersectedByLine(point=(0, 0, 0), axis=(1, 0, 0), tol=1e-4)
        assert len(intersect_faces) == 0, (
            f"Open-through check (line along X in center void): expected 0 face intersections, got {len(intersect_faces)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670259/gpt_generated.stl')
