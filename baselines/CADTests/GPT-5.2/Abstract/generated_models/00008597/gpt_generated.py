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
        side = 40.0      # square side length
        height = 10.0    # extrusion height
    
        # --- Step 1: Square profile on XY plane (centered) ---
        # --- Step 2: Extrude upward to create the solid ---
        result = cq.Workplane("XY").rect(side, side).extrude(height)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: square prism, centered in X/Y, extruded from Z=0 to Z=height
        assert abs(bb.xlen - side) < TOL, f"Overall X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
    
        assert abs(bb.xmin + side / 2) < TOL, f"bb.xmin: expected {-side/2}, got {bb.xmin}"
        assert abs(bb.xmax - side / 2) < TOL, f"bb.xmax: expected {side/2}, got {bb.xmax}"
        assert abs(bb.ymin + side / 2) < TOL, f"bb.ymin: expected {-side/2}, got {bb.ymin}"
        assert abs(bb.ymax - side / 2) < TOL, f"bb.ymax: expected {side/2}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"bb.zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"bb.zmax: expected {height}, got {bb.zmax}"
    
        # Topology checks for a rectangular prism
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edges count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertices count: expected 8, got {result.vertices().size()}"
    
        # All faces are planar; no cylindrical faces expected
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = side * side * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6 * expected_vol, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Centering check: center of mass should be at (0,0,height/2)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"COM.x: expected 0.0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"COM.y: expected 0.0, got {com.y}"
        assert abs(com.z - height / 2) < TOL, f"COM.z: expected {height/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00008597/gpt_generated.stl')
