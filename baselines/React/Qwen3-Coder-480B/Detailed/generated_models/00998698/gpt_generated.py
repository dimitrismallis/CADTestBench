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
        # Define parameters
        rect_length = 0.5
        rect_width = 0.433013
        extrude_height = 0.125
        hex_diameter = 0.5
        leg_length = 0.75
    
        # Calculate cut size for making octagon (10% of smaller dimension)
        cut_size = min(rect_length, rect_width) * 0.1
    
        # Create octagon by defining its vertices
        # Start with rectangle corners, then move them inward to create octagon corners
        half_length = rect_length / 2
        half_width = rect_width / 2
    
        # Octagon vertices (starting from bottom right, going counterclockwise)
        vertices = [
            (half_length - cut_size, -half_width),  # Bottom right
            (half_length, -half_width + cut_size),  # Right bottom
            (half_length, half_width - cut_size),   # Right top
            (half_length - cut_size, half_width),   # Top right
            (-half_length + cut_size, half_width),  # Top left
            (-half_length, half_width - cut_size),  # Left top
            (-half_length, -half_width + cut_size), # Left bottom
            (-half_length + cut_size, -half_width)  # Bottom left
        ]
    
        # Create the octagon
        octagon = cq.Workplane("XY").polyline(vertices).close()
    
        # Extrude the octagonal base
        desk_base = octagon.extrude(extrude_height)
    
        # Now create the hexagonal legs
        result = desk_base
    
        # Create legs at both ends (along X-axis)
        for x_pos in [-half_length, half_length]:
            # Create a workplane perpendicular to the base at the end position
            # We'll use a workplane on the YZ plane, offset in X direction
            leg_workplane = cq.Workplane("YZ", origin=(x_pos, 0, extrude_height/2))
    
            # Draw hexagon on this perpendicular plane
            hexagon = leg_workplane.polygon(6, hex_diameter)
    
            # Extrude in the appropriate direction (+X or -X)
            extrude_direction = 1 if x_pos > 0 else -1
            leg = hexagon.extrude(leg_length * extrude_direction, both=False)
    
            # Union the leg with the result
            result = result.union(leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998698/gpt_generated.stl')
