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
        r = 10.0          # circle radius
        d = 12.0          # center-to-center distance (must be < 2r for overlap)
        h = 20.0          # extrusion height
    
        assert d < 2 * r, "Parameter error: circles must overlap (need d < 2r)."
    
        # --- Step 1: Create a sketch with two overlapping circles (unioned region) ---
        sk = (
            cq.Sketch()
            .push([(-d / 2.0, 0.0), (d / 2.0, 0.0)])
            .circle(r)
        )
    
        # --- Step 2: Extrude the sketch to create the 3D solid ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(h)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box
        exp_x = d + 2.0 * r
        exp_y = 2.0 * r
        exp_z = h
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z: expected {exp_z}, got {bb.zlen}"
    
        # Centering/symmetry
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x - 0.0) < TOL, f"BB center X: expected 0, got {cbb.x}"
        assert abs(cbb.y - 0.0) < TOL, f"BB center Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - (h / 2.0)) < TOL, f"BB center Z: expected {h/2.0}, got {cbb.z}"
    
        # Volume (analytic)
        A_int = 2.0 * (r ** 2) * math.acos(d / (2.0 * r)) - 0.5 * d * math.sqrt(max(0.0, 4.0 * r * r - d * d))
        A_union = 2.0 * math.pi * r * r - A_int
        exp_vol = A_union * h
        actual_vol = solid.Volume()
        assert actual_vol > 1.0, f"Volume sanity: expected > 1 mm^3, got {actual_vol}"
        assert abs(actual_vol - exp_vol) / exp_vol < 0.01, (
            f"Volume: expected {exp_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top+bottom), got {planar_faces}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >=2 side faces, got {cyl_faces}"
    
        # Edge typing on the boundary: typically 4 circular edges (arc segments) + 2 line edges (kernel splits)
        circ_edges = result.edges("%Circle").size()
        line_edges = result.edges("%Line").size()
        assert circ_edges == 4, f"Circular edges: expected 4, got {circ_edges}"
        assert line_edges == 2, f"Line edges: expected 2, got {line_edges}"
    
        # Also ensure there are no other edge types (robustness)
        total_edges = result.edges().size()
        assert total_edges == circ_edges + line_edges, (
            f"Total edges: expected {circ_edges + line_edges} (circles+lines only), got {total_edges}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00671938/gpt_generated.stl')
