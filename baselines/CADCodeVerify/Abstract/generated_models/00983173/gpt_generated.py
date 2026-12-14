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
        square_size = 20
        square_thickness = 3
        hole_diameter = 1.5
        hole_offset = 3  # distance from each edge to hole center
    
        tube_outer_radius = 4
        tube_inner_radius = 2.5
        tube_height = square_thickness + 6  # extends above and below square
    
        # Create the square plate
        plate = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(square_thickness)
        )
    
        # Add four tiny holes near the corners
        plate = (
            plate
            .faces(">Z")
            .workplane()
            .rect(square_size - 2*hole_offset, square_size - 2*hole_offset, forConstruction=True)
            .vertices()
            .hole(hole_diameter)
        )
    
        # Create hollow cylinder (tube), centered on the plate, extending through it
        # Start at -tube_height/2 so it passes through the plate centered at Z=0
        tube = (
            cq.Workplane("XY")
            .workplane(offset=-(tube_height/2))
            .circle(tube_outer_radius)
            .circle(tube_inner_radius)
            .extrude(tube_height)
        )
    
        # Union the tube with the plate (tube centered, passes through plate)
        result = plate.union(tube)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00983173/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00983173/gpt_generated.step')
