import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        square_size = 40.0      # outer square side length
        thickness = 4.0         # plate thickness (Z)
        hole_x = 6.0            # inner rectangular cutout size in X
        hole_y = 3.0            # inner rectangular cutout size in Y
    
        # --- Step 1: Create square plate (extruded) ---
        result = cq.Workplane("XY").rect(square_size, square_size).extrude(thickness)
    
        # --- Step 2: Create tiny empty rectangle in the center (through-cut) ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(hole_x, hole_y)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - square_size) < TOL, f"X size: expected {square_size}, got {bb.xlen}"
        assert abs(bb.ylen - square_size) < TOL, f"Y size: expected {square_size}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z size: expected {thickness}, got {bb.zlen}"
        assert abs((bb.zmin + bb.zmax) / 2.0 - thickness / 2.0) < TOL, (
            f"Z placement: expected centered at z={thickness/2}, got z_center={(bb.zmin + bb.zmax)/2.0}"
        )
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume: outer prism minus inner cut prism
        expected_vol = (square_size * square_size * thickness) - (hole_x * hole_y * thickness)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Faces: for a rectangular through-cut in a rectangular prism:
        #  - 2 outer planar faces (top/bottom)
        #  - 4 outer side planar faces
        #  - 4 inner side planar faces (walls of the rectangular hole)
        # total = 10 planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar face count: expected 10, got {plane_faces}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Center should be void (inside the cutout), but corners should be solid
        assert not solid.isInside((0, 0, thickness / 2.0), tolerance=1e-6), (
            "Center point should be empty (in the rectangular cutout) but was inside solid"
        )
        assert solid.isInside((square_size/2.0 - 1.0, square_size/2.0 - 1.0, thickness/2.0), tolerance=1e-6), (
            "Near-corner point should be inside solid but was not"
        )
    
        # Symmetry / centered mass: should remain centered on X and Y at origin
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, (
            f"Center of mass XY: expected (~0,~0), got ({com.x},{com.y})"
        )
        assert abs(com.z - thickness/2.0) < TOL, (
            f"Center of mass Z: expected {thickness/2.0}, got {com.z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00037161/gpt_generated.stl')
