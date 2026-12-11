import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define dimensions
        height = 10  # Arbitrary base height
        width = 3 * height  # Width is 3x height
        extrude_depth = 5  # Small depth for extrusion
    
        # Create and extrude main rectangle
        result = cq.Workplane("XY").rect(width, height).extrude(extrude_depth)
    
        # Add cutouts
        # Left cutout (3x longer than right)
        left_cutout_length = 6  # Arbitrary length
        right_cutout_length = left_cutout_length / 3  # Right is 1/3 of left
        cutout_height = height * 0.6  # 60% of main height
    
        # Create left cutout
        result = (result
            .faces(">Z").workplane()
            .moveTo(-width/2, 0)
            .rect(left_cutout_length, cutout_height, centered=False)
            .cutBlind(-extrude_depth)
        )
    
        # Create right cutout
        result = (result
            .faces(">Z").workplane()
            .moveTo(width/2 - right_cutout_length, 0)
            .rect(right_cutout_length, cutout_height, centered=False)
            .cutBlind(-extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00999126/gpt_generated.stl')
