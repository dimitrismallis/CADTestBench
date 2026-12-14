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
        # Define parameters
        rect_length = 0.25
        rect_width = 0.75
        rect_height = 0.02
    
        cyl_diameter = 0.07
        cyl_radius = cyl_diameter / 2
        cyl_height = 0.04
    
        # Create the rectangular base
        base = cq.Workplane("XY").box(rect_length, rect_width, rect_height)
    
        # Select one end face (in -X direction) and create a workplane
        # Position cylinders on this face, next to each other along Y axis
        spacing = cyl_diameter * 1.2  # Small gap between cylinders
        y_positions = [-spacing/2, spacing/2]
        points = [(0, y_pos) for y_pos in y_positions]
    
        # Add cylinders on one end of the rectangle
        result = base.faces("<X").workplane(centerOption="CenterOfMass").pushPoints(points).circle(cyl_radius).extrude(cyl_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00986814/gpt_generated.stl')
