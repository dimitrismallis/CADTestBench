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
        surface_length = 200
        surface_width = 100
        surface_thickness = 5
        leg_height = 150
        leg_radius = 30
        corner_cut_size = 20
    
        # Create rectangular surface and extrude first
        surface = (
            cq.Workplane("XY")
            .rect(surface_length, surface_width)
            .extrude(surface_thickness)
        )
    
        # Cut triangles from all four corners to make octagon
        surface = (
            surface.faces(">Z")
            .workplane()
            .vertices()
            .rect(corner_cut_size, corner_cut_size, forConstruction=True)
            .vertices()
            .polygon(3, corner_cut_size * math.sqrt(2))
            .cutBlind(-surface_thickness)  # Cut through the thickness
        )
    
        # Add hexagonal legs on opposite ends
        legs = (
            surface.faces(">Z")
            .workplane()
            # First hexagon on left end
            .transformed(offset=(-surface_length/2 + leg_radius, 0, 0))
            .polygon(6, leg_radius)
            # Second hexagon on right end (mirrored position)
            .transformed(offset=(surface_length/2 - leg_radius, 0, 0))
            .polygon(6, leg_radius)
            .extrude(-leg_height)
        )
    
        # Combine surface and legs
        final_result = surface.union(legs)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998698/gpt_generated.stl')
