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
        cyl_radius = 20.0
        cyl_height = 30.0
    
        # Rectangular void (through-slot) dimensions
        slot_x = 12.0  # length in X
        slot_y = 8.0   # length in Y
    
        # --- Step 1: Create the base cylinder (axis along +Z) ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Step 2: Cut an "empty rectangle" through the cylinder center ---
        # Sketch rectangle on top face and cut through all
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(slot_x, slot_y)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions should remain the cylinder's
        assert abs(bb.xlen - 2 * cyl_radius) < TOL, f"Overall X: expected {2*cyl_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * cyl_radius) < TOL, f"Overall Y: expected {2*cyl_radius}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_height) < TOL, f"Overall Z: expected {cyl_height}, got {bb.zlen}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face type checks:
        # - Outer cylinder contributes 1 cylindrical face
        # - Rectangular cut introduces 0 additional cylindrical faces (only planar faces)
        # Total cylindrical faces should therefore be 1 (outer wall only)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer wall), got {cyl_faces}"
    
        # Planar faces: top + bottom (2) + 4 faces from rectangular through-slot = 6
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 6, f"Planar faces: expected 6 (top,bottom,4 slot walls), got {planar_faces}"
    
        # Volume check: cylinder volume minus rectangular prism volume (slot_x * slot_y * height)
        expected_vol = (math.pi * cyl_radius**2 * cyl_height) - (slot_x * slot_y * cyl_height)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Containment checks:
        # Centerline point should lie in the void (not inside solid)
        assert not solid.isInside((0, 0, cyl_height / 2), tolerance=1e-6), (
            "Containment: expected center point to be in rectangular void (not inside solid), but it is inside."
        )
        # A point near outer radius but away from slot should be inside solid
        assert solid.isInside((cyl_radius - 1.0, 0, cyl_height / 2), tolerance=1e-6), (
            "Containment: expected point near outer wall to be inside solid, but it is not."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00039227/gpt_generated.stl')
