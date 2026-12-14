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
        n_points = 5
        outer_r = 25.0
        inner_r = 11.0
        height = 8.0
    
        # Small deterministic per-vertex perturbations (ensures "slightly different angle" at vertices)
        outer_deltas = [0.0, 0.9, -0.6, 1.2, -0.8]
        inner_deltas = [0.0, -0.5, 0.7, -0.3, 0.4]
    
        # --- Step 1: Create a 5-point star 2D wire (10 vertices, alternating outer/inner) ---
        pts = []
        for i in range(2 * n_points):
            is_outer = (i % 2 == 0)
            k = (i // 2) % n_points  # index among the 5 outer (or 5 inner) vertices
    
            r = (outer_r + outer_deltas[k]) if is_outer else (inner_r + inner_deltas[k])
    
            # Base star angles: 36 deg step, starting from 90 deg to orient one point upward
            theta = math.radians(90.0 - i * (180.0 / n_points))
            x = r * math.cos(theta)
            y = r * math.sin(theta)
            pts.append((x, y))
    
        # --- Step 2: Make face and extrude to 3D ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .wire()
            .toPending()
            .extrude(height)
        )
    
        # --- Step 3: Recenter the solid in XY (perturbations can shift centroid) ---
        solid = result.val()
        c = solid.Center()
        # target center at (0,0,height/2)
        result = result.translate((-c.x, -c.y, (height / 2.0) - c.z))
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # 1) Basic solidity/topology
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # 2) Height/bounding box checks
        assert abs(bb.zlen - height) < TOL, f"Overall Z (height): expected {height}, got {bb.zlen}"
    
        # 3) Centering checks (after explicit recenter)
        c2 = solid.Center()
        assert abs(c2.x) < 0.01, f"Center X: expected 0 after recenter, got {c2.x}"
        assert abs(c2.y) < 0.01, f"Center Y: expected 0 after recenter, got {c2.y}"
        assert abs(c2.z - height / 2.0) < 0.01, f"Center Z: expected {height/2.0}, got {c2.z}"
    
        # 4) Face type/count sanity checks
        top_faces = result.faces(">Z")
        bot_faces = result.faces("<Z")
        assert top_faces.size() == 1, f"Top faces: expected 1, got {top_faces.size()}"
        assert bot_faces.size() == 1, f"Bottom faces: expected 1, got {bot_faces.size()}"
        assert top_faces.faces("%Plane").size() == 1, f"Top planar faces: expected 1, got {top_faces.faces('%Plane').size()}"
        assert bot_faces.faces("%Plane").size() == 1, f"Bottom planar faces: expected 1, got {bot_faces.faces('%Plane').size()}"
    
        # Side faces should be planar; expect 10 side faces (10 polygon edges)
        side_faces = result.faces("#Z")
        assert side_faces.size() == 10, f"Side faces: expected 10 (from 10 edges), got {side_faces.size()}"
        assert side_faces.faces("%Plane").size() == 10, f"Side planar faces: expected 10, got {side_faces.faces('%Plane').size()}"
    
        # 5) No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # 6) Volume consistency: volume ~= (top area * height)
        top_area = top_faces.val().Area()
        expected_vol = top_area * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol:.3f} (area*height), got {actual_vol:.3f} (rel err {rel_err:.4f})"
        )
    
        # 7) Star size sanity: bounding box should be within plausible limits set by radii
        max_outer = max(outer_r + d for d in outer_deltas)
        min_inner = min(inner_r + d for d in inner_deltas)
        assert bb.xlen <= 2 * max_outer + 0.5, f"BB X: expected <= {2*max_outer+0.5}, got {bb.xlen}"
        assert bb.ylen <= 2 * max_outer + 0.5, f"BB Y: expected <= {2*max_outer+0.5}, got {bb.ylen}"
        assert bb.xlen >= 2 * min_inner, f"BB X: expected >= {2*min_inner}, got {bb.xlen}"
        assert bb.ylen >= 2 * min_inner, f"BB Y: expected >= {2*min_inner}, got {bb.ylen}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681589/gpt_generated.stl')
