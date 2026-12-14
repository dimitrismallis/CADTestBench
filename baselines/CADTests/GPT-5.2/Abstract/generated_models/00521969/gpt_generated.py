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
        side = 40.0          # rounded square overall width/height (X/Y)
        corner_r = 6.0       # corner fillet radius
        thickness = 10.0     # extrusion in +Z
    
        # --- Step 1: Build a 2D rounded-square using Sketch API (supports 2D fillets) ---
        sk = cq.Sketch().rect(side, side).vertices().fillet(corner_r)
    
        # --- Step 2: Extrude the rounded-square profile ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(thickness)
    
        # --- Final object verification ---
        TOL = 0.02
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: side x side x thickness, with Z from 0..thickness
        assert abs(bb.xlen - side) < TOL, f"X overall: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Y overall: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z overall: expected {thickness}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Centering: centered in X/Y and at Z=thickness/2
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z - thickness / 2.0) < TOL, f"Center Z: expected {thickness/2.0}, got {c.z}"
    
        # Volume: area(rounded square) * thickness
        # Rounded square area = side^2 - 4*(1 - pi/4)*r^2
        area_rounded = side * side - 4.0 * (1.0 - math.pi / 4.0) * (corner_r ** 2)
        expected_vol = area_rounded * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Topology sanity:
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces by type:
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 6, f"Planar faces: expected 6 (top/bottom + 4 sides), got {planar_faces}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 (corner surfaces), got {cyl_faces}"
    
        total_faces = result.faces().size()
        assert total_faces == 10, f"Total faces: expected 10, got {total_faces}"
    
        # Vertical straight edges: each of the 4 planar side faces has 2 vertical straight boundary edges => 8
        z_line_edges = result.edges("|Z").edges("%Line").size()
        assert z_line_edges == 8, f"Vertical straight edges: expected 8, got {z_line_edges}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00521969/gpt_generated.stl')
