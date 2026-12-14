import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters from prompt ---
        height = 0.010714
        od = 1.5
        id_ = od - 0.342858  # inner diameter
    
        hole_d = 0.105429
    
        outer_r = od / 2.0
        inner_r = id_ / 2.0
    
        # Hole center radius per prompt:
        # (outer diameter/2 - (outer diameter - inner diameter)/4)
        hole_center_r = (od / 2.0) - ((od - id_) / 4.0)
    
        # --- Step 1: Outer disk extrusion ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Step 2: Cut inner bore to form ring ---
        result = result.faces(">Z").workplane().circle(inner_r).cutThruAll()
    
        # --- Step 3: Add 3 through-holes on bolt circle (triangular pattern) ---
        pts = []
        for ang_deg in (0.0, 120.0, 240.0):
            a = math.radians(ang_deg)
            pts.append((hole_center_r * math.cos(a), hole_center_r * math.sin(a)))
    
        result = result.faces(">Z").workplane().pushPoints(pts).hole(hole_d)
    
        # --- Step 4: Rotate -90 degrees about Z ---
        result = result.rotate((0, 0, 0), (0, 0, 1), -90)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - od) < TOL, f"Overall X length: expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"Overall Y length: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
    
        # Center location (rotation about Z keeps center)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected (0,0), got ({c.x},{c.y})"
        assert abs(c.z - height / 2.0) < TOL, f"Center Z: expected {height/2.0}, got {c.z}"
    
        # Volume: annulus minus 3 holes
        ring_area = math.pi * (outer_r**2 - inner_r**2)
        expected_vol = ring_area * height - 3.0 * (math.pi * (hole_d / 2.0) ** 2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err})"
        )
    
        # Cylindrical faces: outer OD (1) + inner ID (1) + 3 hole walls (3) = 5
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, f"Cylindrical faces: expected 5 (OD+ID+3 holes), got {cyl_faces}"
    
        # Top face should have 5 circular edges: OD boundary + ID bore + 3 holes
        top_circ_edges = result.faces(">Z").edges("%Circle").size()
        assert top_circ_edges == 5, (
            f"Top face circular edges: expected 5 (OD+ID+3 holes), got {top_circ_edges}"
        )
    
        # Through-hole verification via line intersection along the axis of each hole:
        # A vertical line through the *center* of a through-hole should intersect exactly
        # the bottom and top planar faces (2 faces). It will NOT intersect the cylindrical wall.
        start_z = -1.0
        for (x, y) in pts:
            hits = solid.facesIntersectedByLine((x, y, start_z), (0, 0, 1), tol=1e-6, direction="AlongAxis")
            assert len(hits) == 2, (
                f"Line-face hits at hole center ({x},{y}): expected 2 (top+bottom), got {len(hits)}"
            )
    
        # Inner bore (ring center) should similarly produce 2 intersections
        bore_hits = solid.facesIntersectedByLine((0, 0, start_z), (0, 0, 1), tol=1e-6, direction="AlongAxis")
        assert len(bore_hits) == 2, (
            f"Line-face hits at ring center (inner bore): expected 2 (top+bottom), got {len(bore_hits)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00521000/gpt_generated.stl')
