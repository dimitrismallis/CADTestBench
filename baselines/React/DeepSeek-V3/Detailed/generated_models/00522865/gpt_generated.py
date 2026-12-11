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
        # Create base rectangle
        base = cq.Workplane("XY").box(1.5, 1.2, 0.147638)
    
        # Cut center hollow
        base = base.faces(">Z").workplane().rect(0.975, 0.675).cutBlind(-0.11811)
    
        # Add second rectangle on top
        second_rect = base.faces(">Z").workplane().rect(1.25274, 0.982742).extrude(0.041339)
    
        # Calculate positions relative to second rectangle's dimensions
        x_offset = (1.25274/2) - 0.390573  # Distance from edge to center of small rect
        y_offset = (0.982742/2) - 0.314204  # Distance from edge to center of small rect
    
        # Add first small rectangle
        small_rect1 = (
            second_rect.faces(">Z").workplane()
            .center(-x_offset, -y_offset)
            .rect(0.059055, 0.11811)
            .extrude(0.088583)
        )
    
        # Mirror the small rectangle across Y-axis
        small_rect2 = (
            small_rect1.faces(">Z").workplane()
            .center(x_offset*2, 0)  # Mirror position
            .rect(0.059055, 0.11811)
            .extrude(0.088583)
        )
    
        # Combine all parts
        final_result = small_rect2
    
        # Center the base vertically (move down by half its height)
        final_result = final_result.translate((0, 0, -0.147638/2))
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00522865/gpt_generated.stl')
