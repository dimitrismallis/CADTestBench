import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        base_length = 80.0   # X direction
        base_width  = 60.0   # Y direction
        base_height = 20.0   # Z direction
    
        upper_length = 80.0  # same length as base
        upper_width  = 30.0  # smaller width (half of base)
        upper_height = 20.0  # same extrusion amount
    
        hole_diameter = 15.0
    
        # Step 1: Create the base rectangle block
        # Centered at origin in XY, extends from Z=0 to Z=base_height
        base = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # Step 2: Create the upper rectangle block
        # Same length, smaller width, placed at one end (+Y end) of the base
        # The base extends from Y = -30 to Y = +30
        # Upper block width = 30, placed at +Y end: from Y = 0 to Y = +30
        # Center of upper block in Y = +15
        # Extrude upward from Z = base_height to Z = base_height + upper_height
    
        upper = (
            cq.Workplane("XY", origin=(0, base_width/2 - upper_width/2, base_height))
            .rect(upper_length, upper_width)
            .extrude(upper_height)
        )
    
        # Combine base and upper block
        result = base.union(upper)
    
        # Step 3: Create a circular hole through the center of the upper block
        # Center of upper block in XY: x=0, y = base_width/2 - upper_width/2 = 15
        # The hole passes through both blocks (total height = base_height + upper_height = 40)
        # We cut from the top face of the upper block downward through all
    
        hole_x = 0
        hole_y = base_width/2 - upper_width/2  # = 15
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(hole_x, hole_y)
            .circle(hole_diameter / 2)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998843/gpt_generated.stl')
