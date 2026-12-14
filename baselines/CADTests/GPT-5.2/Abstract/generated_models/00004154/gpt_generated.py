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
        length = 80.0   # overall X
        width  = 50.0   # overall Y
        height = 12.0   # overall Z
        corner_r = 8.0  # fillet radius on vertical edges (rounded rectangle corners)
    
        assert corner_r > 0
        assert corner_r <= min(length, width) / 2.0
    
        # --- Step 1: Create a rectangular prism by extruding a rectangle ---
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # --- Step 2: Round the 4 vertical edges to make a rounded-rectangle prism ---
        # Select only the vertical edges (parallel to Z) and fillet them.
        result = base.edges("|Z").fillet(corner_r)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks (fillet should not change overall extents)
        assert abs(bb.xlen - length) < TOL, f"Overall X: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at Z=0: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Top at Z=height: expected {height}, got {bb.zmax}"
    
        # Centering (rect is centered on origin; extrude goes +Z)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"Centered in X: expected 0, got {cbb.x}"
        assert abs(cbb.y) < TOL, f"Centered in Y: expected 0, got {cbb.y}"
        assert abs(cbb.z - height / 2.0) < TOL, f"Centered in Z: expected {height/2.0}, got {cbb.z}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face type expectations after filleting 4 vertical edges:
        # Planes: top + bottom + 4 side planes = 6 planar faces
        # Cylinders: 4 quarter-cylinder faces along corners
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 4, f"Cylindrical faces: expected 4, got {result.faces('%Cylinder').size()}"
    
        # Volume check: area(rounded rect) * height
        area_2d = length * width - (4.0 - math.pi) * (corner_r ** 2)
        expected_vol = area_2d * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Top and bottom face counts by location
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00004154/gpt_generated.stl')
