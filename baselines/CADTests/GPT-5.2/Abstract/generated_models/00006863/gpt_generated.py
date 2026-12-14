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
        width = 40.0     # X size (mm)
        height = 25.0    # Y size (mm)
        thickness = 8.0  # Z extrusion (mm)
    
        # --- Step 1: Create a rectangle sketch on the XY plane ---
        # Centered at origin by default.
        result = cq.Workplane("XY").rect(width, height)
    
        # --- Step 2: Extrude the sketch into a solid in +Z direction ---
        result = result.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should be width x height x thickness
        assert abs(bb.xlen - width) < TOL, f"Overall X: expected {width}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z: expected {thickness}, got {bb.zlen}"
    
        # Since default extrude is symmetric about XY sketch plane? In CadQuery, extrude goes +Z
        # from the workplane, so bottom should be at z=0 and top at z=thickness.
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - thickness) < TOL, f"Z max: expected {thickness}, got {bb.zmax}"
    
        # Solid center should be at (0,0,thickness/2)
        c = solid.Center()
        assert abs(c.x - 0.0) < TOL, f"Center X: expected 0.0, got {c.x}"
        assert abs(c.y - 0.0) < TOL, f"Center Y: expected 0.0, got {c.y}"
        assert abs(c.z - thickness / 2.0) < TOL, f"Center Z: expected {thickness/2.0}, got {c.z}"
    
        # Volume check
        expected_vol = width * height * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks for a rectangular prism:
        # 6 planar faces, 12 straight edges, 8 vertices
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges("%Line").size() == 12, f"Line edges: expected 12, got {result.edges('%Line').size()}"
        assert result.edges().size() == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Face orientation sanity: exactly one top and one bottom face parallel to XY plane
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00006863/gpt_generated.stl')
