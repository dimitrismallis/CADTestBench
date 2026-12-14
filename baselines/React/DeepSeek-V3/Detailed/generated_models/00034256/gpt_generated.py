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
        base_length = 0.75
        u_width = 0.3
        wall_thickness = 0.1
        base_height = 0.15
        clamp_height = 0.45
        extension_width = 0.45
    
        # Create U-shaped profile with precise dimensions
        u_profile = (
            cq.Workplane("XY")
            .rect(base_length, u_width)  # Outer rectangle
            .rect(base_length - 2*wall_thickness, u_width - wall_thickness)
            .extrude(base_height)
        )
    
        # Add precisely positioned closing plate
        closing_plate = (
            cq.Workplane("XY")
            .rect(base_length, extension_width)
            .extrude(base_height)
            .translate((0, u_width/2 - wall_thickness/2, 0))
        )
    
        # Combine U-profile and closing plate
        bracket = u_profile.union(closing_plate)
    
        # Create clamping elements as separate solids first
        clamp_left = (
            cq.Workplane("XY")
            .workplane(offset=base_height)
            .moveTo(-base_length/2 + wall_thickness, 0)
            .rect(wall_thickness*1.5, extension_width/1.5)
            .extrude(clamp_height - base_height)
        )
    
        clamp_right = (
            cq.Workplane("XY")
            .workplane(offset=base_height)
            .moveTo(base_length/2 - wall_thickness, 0)
            .rect(wall_thickness*1.5, extension_width/1.5)
            .extrude(clamp_height - base_height)
        )
    
        # Combine all parts
        final_result = bracket.union(clamp_left).union(clamp_right)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00034256/gpt_generated.stl')
