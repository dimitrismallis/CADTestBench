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
        # Triangle parameters
        side_length = 0.929516
        height = math.sqrt(3)/2 * side_length  # Height of equilateral triangle
    
        # Semicircle parameters
        semicircle_diameter = (2/3) * side_length
        semicircle_radius = semicircle_diameter / 2
    
        # Create and extrude the triangle pointing downward
        result = (
            cq.Workplane("XY")
            .polygon(3, side_length, circumscribed=False)
            .rotate((0, 0, 0), (0, 0, 1), 180)  # Rotate to point downward
            .extrude(0.3)  # Extrude first to create 3D object
        )
    
        # Calculate exact vertex position (bottom point)
        vertex_y = -height * 2/3  # More precise vertex position
    
        # Add semicircle cutout at bottom vertex
        result = (
            result
            .faces("<Z")  # Select bottom face
            .workplane(centerOption="CenterOfMass")
            .moveTo(0, vertex_y)  # Position at exact vertex
            .radiusArc((0, vertex_y + semicircle_radius), semicircle_radius)  # Draw semicircle
            .close()  # Close the wire
            .cutBlind(-0.3)  # Cut through the thickness
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998714/gpt_generated.stl')
