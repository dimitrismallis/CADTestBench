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
        # Dimensions
        cyl_height = 0.6
        cyl_diameter = 1.498046
        cyl_radius = cyl_diameter / 2  # 0.749023
    
        hole_diameter = 0.748126
    
        channel_length = 0.188827  # extends outward
        channel_width = cyl_diameter / 2  # ~0.749023
        channel_depth = cyl_height  # 0.6
    
        padding = 0.142454  # from edge of cylinder
    
        # Create main cylinder
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # Cut center hole through the cylinder
        result = cylinder.faces(">Z").workplane().hole(hole_diameter)
    
        # Channel positioning:
        # The channel is attached to the outer edge with padding from the edge
        # padding from edge means: the channel's inner face is at (cyl_radius - padding) from center
        # So the channel center x = (cyl_radius - padding) + channel_length/2
        channel_center_x = cyl_radius - padding + channel_length / 2
        channel_center_y = 0
        channel_center_z = 0  # centered vertically (cylinder is centered at z=0)
    
        # Create the channel as a box and union it
        channel = (
            cq.Workplane("XY")
            .box(channel_length, channel_width, channel_depth, centered=True)
            .translate((channel_center_x, channel_center_y, channel_center_z))
        )
    
        result = result.union(channel)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672309/gpt_generated.stl')
