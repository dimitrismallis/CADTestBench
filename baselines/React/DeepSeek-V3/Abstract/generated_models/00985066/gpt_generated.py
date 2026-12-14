import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define improved dimensions
        top_length = 120  # longer table top
        top_width = 25    # slightly wider top
        leg_width = 20    # narrower legs for better proportions
        leg_height = 80   # taller legs
        thickness = 8     # thicker material
        fillet_radius = 3 # radius for edge rounding
    
        # Create horizontal top section with fillets
        top = (
            cq.Workplane("XY")
            .rect(top_length, top_width)
            .extrude(thickness)
            .edges("|Z")
            .fillet(fillet_radius)
        )
    
        # Create left leg with proper connection to top
        left_leg = (
            cq.Workplane("XY")
            .rect(leg_width, leg_height)
            .extrude(thickness)
            .translate((-top_length/2 + leg_width/2, -(leg_height/2 + top_width/2), 0))
            .edges("|Z")
            .fillet(fillet_radius)
        )
    
        # Create right leg
        right_leg = (
            cq.Workplane("XY")
            .rect(leg_width, leg_height)
            .extrude(thickness)
            .translate((top_length/2 - leg_width/2, -(leg_height/2 + top_width/2), 0))
            .edges("|Z")
            .fillet(fillet_radius)
        )
    
        # Combine all parts with proper positioning
        inverted_table = (
            top
            .union(left_leg)
            .union(right_leg)
        )
    
        return inverted_table
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00985066/gpt_generated.stl')
