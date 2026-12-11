import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (a "very long" cylinder) ---
        radius = 5.0
        height = 300.0  # very long relative to radius
    
        # --- Step 1-2: Create the cylinder (axis along +Z) ---
        result = cq.Workplane("XY").cylinder(height, radius, direct=(0, 0, 1))
    
        # --- Final object verification ---
        TOL = 0.01
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - 2 * radius) < TOL, f"X size: expected {2*radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * radius) < TOL, f"Y size: expected {2*radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face topology: 2 planar caps + 1 cylindrical lateral face
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Ensure caps exist at expected Z extents
        top_face = result.faces(">Z").val()
        bot_face = result.faces("<Z").val()
        assert abs(top_face.CenterOfBoundBox().z - (height / 2)) < TOL, (
            f"Top face Z: expected {height/2}, got {top_face.CenterOfBoundBox().z}"
        )
        assert abs(bot_face.CenterOfBoundBox().z - (-height / 2)) < TOL, (
            f"Bottom face Z: expected {-height/2}, got {bot_face.CenterOfBoundBox().z}"
        )
    
        # Symmetry / centering
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # Volume check
        expected_vol = math.pi * radius**2 * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00001411/gpt_generated.stl')
