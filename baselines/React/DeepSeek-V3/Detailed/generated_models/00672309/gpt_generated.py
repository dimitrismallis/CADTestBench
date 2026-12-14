import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main dimensions
        cylinder_height = 0.6
        cylinder_radius = 1.498046 / 2
        hole_diameter = 0.748126
        channel_length = 0.188827
        channel_width = cylinder_radius  # Half diameter as specified
        edge_padding = 0.142454
    
        # Create main cylinder with hole
        result = (
            cq.Workplane("XY")
            .cylinder(cylinder_height, cylinder_radius)
            .faces(">Z").workplane()
            .hole(hole_diameter, cylinder_height)
        )
    
        # Create and position channel - now properly attached to cylinder
        channel = (
            cq.Workplane("XY")
            .box(channel_length, channel_width, cylinder_height, 
                 centered=(False, True, False))
            .translate((cylinder_radius - edge_padding - channel_length/2, 0, 0))
        )
    
        # Combine cylinder and channel
        result = result.union(channel)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672309/gpt_generated.stl')
