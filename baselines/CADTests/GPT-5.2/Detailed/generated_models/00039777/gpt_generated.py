import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters from prompt ---
        H = 0.103604
        L = 0.725228
        a = L / 4 + 0.0155
    
        # Vertex coordinates (in XY) as given
        pts = [
            (0.0, 0.0),
            (L, 0.0),
            (0.932436, a),
            (1.05676, L / 2),
            (0.932436, L - a),
            (L, L),
            (0.0, L),
        ]
    
        # --- Step 1: Create the 2D profile from vertices ---
        wp = cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 2: Extrude to height ---
        result = wp.extrude(H)
    
        # --- Step 3: Translate / rotate for proper orientation ---
        # Since explicit transform values were not provided, interpret "proper orientation" as:
        # - extrude along +Z
        # - translate so the minimum corner is at the origin
        solid0 = result.val()
        bb0 = solid0.BoundingBox()
        result = result.translate((-bb0.xmin, -bb0.ymin, -bb0.zmin))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Basic placement checks
        assert abs(bb.xmin) < TOL and abs(bb.ymin) < TOL and abs(bb.zmin) < TOL, \
            f"Min corner: expected (0,0,0), got ({bb.xmin},{bb.ymin},{bb.zmin})"
    
        # Bounding box dimensions
        expected_xlen = max(p[0] for p in pts) - min(p[0] for p in pts)  # 1.05676
        expected_ylen = max(p[1] for p in pts) - min(p[1] for p in pts)  # 0.725228
        assert abs(bb.xlen - expected_xlen) < TOL, f"X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces should all be planar for a polygonal extrude
        total_faces = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == total_faces, f"Planar faces: expected all planar ({total_faces}), got {plane_faces}"
    
        # For an extruded 7-edge polygon: 2 caps + 7 side faces = 9
        assert total_faces == 9, f"Face count: expected 9 (2 caps + 7 sides), got {total_faces}"
        assert result.faces(">Z").size() == 1, f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        # Verify top perimeter edge count matches the intended "broken edges" outline (7 edges)
        top_face = result.faces(">Z").val()
        top_wires = top_face.Wires()
        assert len(top_wires) == 1, f"Top wires: expected 1 outer wire, got {len(top_wires)}"
        top_edges = top_wires[0].Edges()
        assert len(top_edges) == 7, f"Top perimeter edges: expected 7, got {len(top_edges)}"
    
        # Volume check: polygon area (shoelace) * height
        x = np.array([p[0] for p in pts] + [pts[0][0]])
        y = np.array([p[1] for p in pts] + [pts[0][1]])
        area = 0.5 * abs(np.dot(x[:-1], y[1:]) - np.dot(y[:-1], x[1:]))
        expected_vol = area * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, \
            f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Feature-specific check consistent with provided coordinates:
        # There should be exactly three vertices on the outline with x > L (the two "break" points and the tip).
        count_x_gt_L = sum(1 for (xx, yy) in pts if xx > L)
        assert count_x_gt_L == 3, f"Vertices with x>L: expected 3, got {count_x_gt_L}"
    
        # Ensure the max-X is indeed at the tip vertex x=1.05676 (after translation: xmax==xlen)
        assert abs(bb.xmax - expected_xlen) < TOL, f"X max: expected {expected_xlen}, got {bb.xmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00039777/gpt_generated.stl')
