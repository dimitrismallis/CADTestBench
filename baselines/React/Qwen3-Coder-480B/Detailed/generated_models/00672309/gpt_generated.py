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
        cylinder_height = 0.6
        cylinder_diameter = 1.498046
        cylinder_radius = cylinder_diameter / 2
    
        hole_diameter = 0.748126
        hole_radius = hole_diameter / 2
    
        channel_length = 0.188827
        channel_width = cylinder_diameter / 2  # Half the cylinder diameter
        channel_depth = cylinder_height
        channel_padding = 0.142454
    
        # Create the main cylinder
        result = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create the central hole
        result = result.faces(">Z").workplane().hole(hole_diameter, cylinder_height)
    
        # Create the rectangular channel
        # Position it so that there's a padding of 0.142454 from the cylinder edge
        # Channel center should be at: cylinder_radius + (channel_width/2) + channel_padding
        # But since we want it attached to the edge with padding, it should be:
        # Channel center should be at: cylinder_radius + channel_padding + (channel_width/2)
        channel_x_position = cylinder_radius + channel_padding + (channel_width / 2)
    
        channel = (
            cq.Workplane("XY")
            .center(channel_x_position, 0)
            .rect(channel_length, channel_width)
            .extrude(channel_depth)
        )
    
        # Subtract the channel from the cylinder (as it's meant to be a channel/recess)
        result = result.cut(channel)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672309/gpt_generated.stl')
