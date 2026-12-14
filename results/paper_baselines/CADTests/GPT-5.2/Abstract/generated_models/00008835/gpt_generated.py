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
        side = 40.0          # square side length (mm)
        height = 200.0       # "extensive" extrusion height (mm)
        centered = (True, True, False)  # base on Z=0, extrude to +Z
    
        # --- Step 1: Create a square-based prism by extruding a square ---
        result = (
            cq.Workplane("XY")
            .rect(side, side)
            .extrude(height, combine=True)
        )
    
        # Ensure placement: base at Z=0 (i.e., not centered in Z)
        # Achieve this by translating if necessary (robust against CadQuery defaults)
        bb = result.val().BoundingBox()
        if abs(bb.zmin - 0.0) > 1e-9:
            result = result.translate((0, 0, -bb.zmin))
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - side) < TOL, f"Overall X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
        assert abs(bb.xmin + side/2) < TOL and abs(bb.xmax - side/2) < TOL, (
            f"X extents: expected [{-side/2}, {side/2}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + side/2) < TOL and abs(bb.ymax - side/2) < TOL, (
            f"Y extents: expected [{-side/2}, {side/2}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - height) < TOL, (
            f"Z extents: expected [0, {height}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # Topology checks for a rectangular prism
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Face type checks
        assert result.faces("%Plane").size() == 6, (
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check
        expected_vol = side * side * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass symmetry check: centered in X/Y, mid-height in Z
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - height/2) < TOL, f"Center of mass Z: expected {height/2}, got {com.z}"
    
        # Ensure there is exactly one top face and one bottom face at extrema
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00008835/gpt_generated.stl')
