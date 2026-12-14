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
        base = 0.95149
        height = 0.15482
        thickness = 0.11183
    
        # --- Step 1: Create 2D isosceles triangle on XY plane ---
        # Base centered on X axis (Y=0), apex at (0, height)
        tri = (
            cq.Workplane("XY")
            .moveTo(-base / 2.0, 0)
            .lineTo(base / 2.0, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Step 2: Extrude to form 3D triangular prism ---
        result = tri.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - base) < TOL, f"X length (base): expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Y length (triangle height): expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length (extrude): expected {thickness}, got {bb.zlen}"
    
        # Placement checks (base at y=0, apex at y=height, extrude from z=0 to z=thickness)
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - height) < TOL, f"Y max: expected {height}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"X centered: expected 0.0, got {(bb.xmin + bb.xmax) / 2.0}"
    
        # Volume check: area(triangle)*thickness
        tri_area = 0.5 * base * height
        expected_vol = tri_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology: triangular prism has 5 faces total: 2 triangular planar + 3 rectangular planar
        face_count = result.faces().size()
        plane_face_count = result.faces("%Plane").size()
        assert face_count == 5, f"Face count: expected 5, got {face_count}"
        assert plane_face_count == 5, f"Planar face count: expected 5, got {plane_face_count}"
        assert result.faces(">Z").size() == 1, f"Top face count (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Solidity / containment spot checks
        # A point well inside the prism:
        inside_pt = (0.0, height * 0.25, thickness * 0.5)
        assert solid.isInside(inside_pt, tolerance=1e-6), f"Containment: expected inside at {inside_pt}"
        # A point just above the prism:
        outside_pt = (0.0, height * 0.25, thickness + 0.01)
        assert not solid.isInside(outside_pt, tolerance=1e-6), f"Containment: expected outside at {outside_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520453/gpt_generated.stl')
