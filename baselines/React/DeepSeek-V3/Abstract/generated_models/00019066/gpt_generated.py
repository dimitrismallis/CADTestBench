import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define base dimensions
        width = 10
        length = width * 1.5
        height = 5  # Small extrusion height for the base
    
        # Create base rectangle
        base = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Add small rod at one corner (now inset slightly)
        rod_width = 3  # Slightly wider for better proportions
        rod_length = 3
        rod_height = length * 3
        inset = 1.5  # Distance to inset from edge
    
        rod = (
            base.faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .transformed(offset=(-length/2 + rod_width/2 + inset, 
                                width/2 - rod_width/2 - inset, 
                                0))  # Move to inset position
            .rect(rod_width, rod_length)  # Create rod profile
            .extrude(rod_height)  # Extrude rod
        )
    
        return base.add(rod)
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00019066/gpt_generated.stl')
