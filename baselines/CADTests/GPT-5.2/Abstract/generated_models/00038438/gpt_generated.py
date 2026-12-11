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
        # Rhombus defined by its diagonals (axis-aligned diamond):
        d1 = 60.0  # diagonal along X
        d2 = 40.0  # diagonal along Y
        h = 12.0   # extrusion height
    
        # Derived half-diagonals
        a = d1 / 2.0
        b = d2 / 2.0
    
        # --- Step 1: Create rhombus (diamond) wire on XY plane ---
        # Vertices: (a,0), (0,b), (-a,0), (0,-b)
        base = (
            cq.Workplane("XY")
            .moveTo(a, 0)
            .lineTo(0, b)
            .lineTo(-a, 0)
            .lineTo(0, -b)
            .close()
        )
    
        # --- Step 2: Extrude to create 3D solid ---
        result = base.extrude(h)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: X = d1, Y = d2, Z = h
        assert abs(bb.xlen - d1) < TOL, f"Overall X: expected {d1}, got {bb.xlen}"
        assert abs(bb.ylen - d2) < TOL, f"Overall Y: expected {d2}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z: expected {h}, got {bb.zlen}"
    
        # Should be centered on origin in X/Y; Z should run from 0 to h (default extrude direction +Z)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected ~0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected ~0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"Z max: expected {h}, got {bb.zmax}"
    
        # Face counts: 6 planar faces (top, bottom, and 4 side faces for a 4-sided prism)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Top and bottom faces should be unique at max/min Z
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Expected volume: area(rhombus) * h; area = (d1*d2)/2 for diagonals of a rhombus
        expected_area = (d1 * d2) / 2.0
        expected_vol = expected_area * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Sanity: a point near center should be inside; a point outside bbox should not
        assert solid.isInside((0, 0, h / 2.0), tolerance=1e-6), "Containment: expected center point inside solid"
        assert not solid.isInside((a + 1.0, 0, h / 2.0), tolerance=1e-6), "Containment: expected outside point not inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00038438/gpt_generated.stl')
