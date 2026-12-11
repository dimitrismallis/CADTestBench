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
        side_length = 30  # Length of each side of the equilateral triangle
        semicircle_diameter = (2/3) * side_length  # 2/3 of side length
        semicircle_radius = semicircle_diameter / 2
        extrusion_height = 10
    
        # Create the equilateral triangle pointing downward
        triangle = (
            cq.Workplane("XY")
            .polygon(3, side_length, circumscribed=True)
            .rotate((0, 0, 0), (0, 0, 1), 180)  # Rotate to point downward
            .extrude(extrusion_height)  # First create the solid
        )
    
        # Create semicircular cutout at bottom vertex
        cutout = (
            triangle.faces("<Z")  # Work on bottom face
            .vertices("<Y")  # Select bottom vertex
            .workplane(centerOption="ProjectedOrigin")  # Precise positioning
            .moveTo(0, 0)  # Center at vertex
            .threePointArc(
                (semicircle_radius, 0),  # Arc point
                (0, -semicircle_radius)  # End point
            )
            .close()  # Close the wire
            .cutBlind(-extrusion_height)  # Cut through the entire height
        )
    
        return cutout
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, '/home/make/GIT_CODE/cad-experiments-runner/experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998714/gpt_generated.stl')
