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
        # Parameters for the trapezoid
        base_width = 40    # length of the bottom base
        top_width = 20     # length of the top base
        height = 20        # height of the trapezoid (distance between bases)
        prism_thickness = 10  # thickness of the prism (extrusion distance)
    
        # The Sketch API's .trapezoid(w, h, angle) creates a symmetric trapezoid
        # angle = angle between base and side (degrees)
        # For a regular trapezoid, use angle=90 for vertical sides, or <90 for slanted sides
        # To get the desired top width, calculate angle:
        # tan(theta) = (base_width - top_width) / (2 * height)
        angle_rad = math.atan2((base_width - top_width), (2 * height))
        angle_deg = 180 - math.degrees(angle_rad) * 2  # Sketch API expects the top angle
    
        # Create the trapezoid sketch
        trapezoid_sketch = cq.Sketch().trapezoid(base_width, height, angle_deg)
    
        # Extrude the sketch to make a prism
        result = cq.Workplane("XY").placeSketch(trapezoid_sketch).extrude(prism_thickness)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00985494/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00985494/gpt_generated.step')
