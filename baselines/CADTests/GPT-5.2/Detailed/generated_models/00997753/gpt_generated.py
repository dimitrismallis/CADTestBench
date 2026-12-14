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
        # Parameters (units as given, treated as mm)
        outer_size = 1.5
        outer_fillet = 0.157235
        h = 0.655147
    
        inner_size = 1.44759
        inner_fillet = 0.13103
        inner_depth = 0.655147
    
        # --- Step 1: Outer rounded square (Sketch) and extrude ---
        outer_sk = cq.Sketch().rect(outer_size, outer_size).vertices().fillet(outer_fillet)
        result = cq.Workplane("XY").placeSketch(outer_sk).extrude(h)
    
        # --- Step 2: Inner rounded square (Sketch) on top face and cut down full height ---
        inner_sk = cq.Sketch().rect(inner_size, inner_size).vertices().fillet(inner_fillet)
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").placeSketch(inner_sk).cutBlind(-inner_depth)
    
        # --- Step 3: Center vertically by translating down half the height (final Z centered at 0) ---
        result = result.translate((0, 0, -h / 2.0))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should match outer footprint and height; centered about Z=0
        assert abs(bb.xlen - outer_size) < TOL, f"X size: expected {outer_size}, got {bb.xlen}"
        assert abs(bb.ylen - outer_size) < TOL, f"Y size: expected {outer_size}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Height: expected {h}, got {bb.zlen}"
        assert abs(bb.zmin + h/2.0) < TOL, f"Bottom Z: expected {-h/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - h/2.0) < TOL, f"Top Z: expected {h/2.0}, got {bb.zmax}"
    
        # Centering in XY and Z about bounding box
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, f"XY center: expected (0,0), got ({cbb.x},{cbb.y})"
        assert abs(cbb.z - 0.0) < TOL, f"Z center: expected 0, got {cbb.z}"
    
        # Volume check: outer minus inner (both same height)
        def rounded_square_area(s, r):
            return s * s - (4.0 - math.pi) * (r * r)
    
        outer_area = rounded_square_area(outer_size, outer_fillet)
        inner_area = rounded_square_area(inner_size, inner_fillet)
        expected_vol = (outer_area - inner_area) * h
        actual_vol = solid.Volume()
        assert expected_vol > 0, f"Expected volume must be positive, got {expected_vol}"
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # There should be exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: 4 outer corner rounds + 4 inner corner rounds
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 8, f"Cylindrical faces: expected 8 (4 outer + 4 inner), got {cyl_faces}"
    
        # Hollow check: a point well inside the inner cavity should be outside the solid
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Cavity: expected center point to be void, but it is inside solid"
        )
    
        # Wall check: point near outer boundary but outside inner boundary at mid-height should be inside
        test_pt = (outer_size / 2 - 0.02, 0, 0.0)
        assert solid.isInside(test_pt, tolerance=1e-6), (
            f"Wall: expected point {test_pt} to be inside solid, but it is void"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997753/gpt_generated.stl')
