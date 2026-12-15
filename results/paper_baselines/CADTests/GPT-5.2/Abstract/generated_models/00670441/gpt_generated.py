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
        n_sides = 8
        across_flats = 40.0
        height = 12.0
    
        # For regular n-gon:
        # apothem a = R*cos(pi/n); across_flats = 2a
        R = across_flats / (2.0 * math.cos(math.pi / n_sides))
        a = across_flats / 2.0
    
        # --- Step 1: Build an octagon with flats aligned to X/Y ---
        # Create vertices at angles theta = pi/n + k*2pi/n so that a flat is centered on +X direction.
        # This makes the extreme X/Y coordinates equal to the apothem a, so bbox xlen=ylen=across_flats.
        pts = []
        for k in range(n_sides):
            theta = (math.pi / n_sides) + k * (2.0 * math.pi / n_sides)
            pts.append((R * math.cos(theta), R * math.sin(theta)))
    
        wp = cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 2: Extrude ---
        result = wp.extrude(height)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - across_flats) < TOL, f"Overall X (across flats): expected {across_flats}, got {bb.xlen}"
        assert abs(bb.ylen - across_flats) < TOL, f"Overall Y (across flats): expected {across_flats}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Centering
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center Y: expected 0, got {c.y}"
        assert abs(c.z - height / 2.0) < TOL, f"Center Z: expected {height/2.0}, got {c.z}"
    
        # Topology for an extruded n-gon prism
        expected_faces = n_sides + 2
        expected_edges = 3 * n_sides
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == expected_faces, f"Faces: expected {expected_faces}, got {result.faces().size()}"
        assert result.edges().size() == expected_edges, f"Edges: expected {expected_edges}, got {result.edges().size()}"
    
        assert result.faces("#Z").size() == n_sides, f"Side faces (#Z): expected {n_sides}, got {result.faces('#Z').size()}"
        assert result.faces("|Z").size() == 2, f"Cap faces (|Z): expected 2, got {result.faces('|Z').size()}"
    
        # Volume check: A = (n/2)*R^2*sin(2*pi/n)
        area_expected = (n_sides / 2.0) * (R ** 2) * math.sin(2.0 * math.pi / n_sides)
        vol_expected = area_expected * height
        vol_actual = solid.Volume()
        rel_err = abs(vol_actual - vol_expected) / vol_expected
        assert rel_err < 1e-4, f"Volume: expected {vol_expected:.6f}, got {vol_actual:.6f} (rel err {rel_err:.2e})"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670441/gpt_generated.stl')
