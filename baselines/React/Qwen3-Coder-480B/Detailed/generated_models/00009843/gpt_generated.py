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
        # Define dimensions
        base_length = 1.40217
        base_width = 0.062517
        base_height = 0.75
    
        middle_length = 1.27174
        middle_width = 0.103421
        middle_height = 0.75
    
        trapezoid_base_width = 1.33696
        trapezoid_height = 0.75
        trapezoid_angle = 72  # degrees
    
        # Calculate trapezoid top width
        # For an isosceles trapezoid with vertical sides at 72 degrees:
        # Top width = Base width - 2 * (height * tan(90° - angle))
        trapezoid_top_width = trapezoid_base_width - 2 * (trapezoid_height * math.tan(math.radians(90 - trapezoid_angle)))
    
        # Create base rectangle
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create middle rectangle and position it on top of base
        middle = cq.Workplane("XY").workplane(offset=base_height).box(middle_length, middle_width, middle_height)
    
        # Create trapezoid using Sketch API
        # We'll create a trapezoid profile and extrude it
        s = cq.Sketch()
        # Define trapezoid points (centered at origin)
        half_base = trapezoid_base_width / 2
        half_top = trapezoid_top_width / 2
    
        # Create trapezoid using segments
        s = (cq.Sketch()
             .segment((-half_base, -trapezoid_height/2), (half_base, -trapezoid_height/2))  # Bottom side
             .segment((half_base, -trapezoid_height/2), (half_top, trapezoid_height/2))     # Right side
             .segment((half_top, trapezoid_height/2), (-half_top, trapezoid_height/2))      # Top side
             .segment((-half_top, trapezoid_height/2), (-half_base, -trapezoid_height/2))   # Left side
             .assemble())  # Assemble into a face
    
        # Position trapezoid on top of middle rectangle
        trapezoid = cq.Workplane("XY").workplane(offset=base_height + middle_height).placeSketch(s).extrude(trapezoid_height)
    
        # Combine all parts
        result = base.union(middle).union(trapezoid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00009843/gpt_generated.stl')
