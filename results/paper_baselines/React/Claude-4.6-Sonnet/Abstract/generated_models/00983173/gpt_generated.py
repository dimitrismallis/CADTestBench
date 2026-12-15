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
        # Parameters
        plate_size = 60.0       # square plate side length
        plate_thickness = 5.0   # slight extrusion of the square
    
        corner_hole_diameter = 4.0   # tiny circular holes near corners
        corner_margin = 8.0          # distance from edge to hole center
    
        cylinder_outer_radius = 12.0  # outer radius of hollow cylinder
        cylinder_inner_radius = 8.0   # inner radius (hollow part)
        cylinder_height = 30.0        # total height of cylinder (extends through plate)
    
        # Step 1: Create the square plate
        plate = (
            cq.Workplane("XY")
            .rect(plate_size, plate_size)
            .extrude(plate_thickness)
        )
    
        # Step 2: Add four tiny circular holes near the corners
        # Corner positions: offset from center by (plate_size/2 - corner_margin)
        offset = plate_size / 2 - corner_margin
        corner_positions = [
            ( offset,  offset),
            (-offset,  offset),
            (-offset, -offset),
            ( offset, -offset),
        ]
    
        plate = (
            plate
            .faces(">Z")
            .workplane()
            .pushPoints(corner_positions)
            .hole(corner_hole_diameter)
        )
    
        # Step 3: Create a hollow cylinder centered at the origin
        # The cylinder should extend through the plate (centered on plate mid-height)
        # Plate goes from z=0 to z=plate_thickness, center at z=plate_thickness/2
        # Cylinder centered at z=plate_thickness/2, extending cylinder_height total
    
        cylinder_z_center = plate_thickness / 2
        cylinder_z_bottom = cylinder_z_center - cylinder_height / 2
    
        hollow_cylinder = (
            cq.Workplane("XY", origin=(0, 0, cylinder_z_bottom))
            .circle(cylinder_outer_radius)
            .circle(cylinder_inner_radius)
            .extrude(cylinder_height)
        )
    
        # Step 4: Union the hollow cylinder with the plate
        result = plate.union(hollow_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00983173/gpt_generated.stl')
