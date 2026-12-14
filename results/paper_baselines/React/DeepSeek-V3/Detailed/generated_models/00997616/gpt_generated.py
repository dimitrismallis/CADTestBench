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
        rect_width = 1.30586
        rect_height = 0.616516
        total_height = 1.25576
        triangle_height = total_height - rect_height
        corner_cut_base = 0.019678
        corner_cut_height = 0.101205
        extrude_height = 0.023051
    
        # Create base sketch
        sketch = (
            cq.Sketch()
            # Main rectangle
            .rect(rect_width, rect_height, mode='a')
            # Add triangle on top (isosceles triangle)
            .push([(0, rect_height/2 + triangle_height/2)])
            .polygon(nSides=3, diameter=rect_width, mode='a')
            .reset()
            # Cut bottom-left corner triangle
            .push([(-rect_width/2 + corner_cut_base/2, -rect_height/2)])
            .polygon(nSides=3, diameter=corner_cut_base, mode='s')
            .reset()
            # Cut bottom-right corner triangle
            .push([(rect_width/2 - corner_cut_base/2, -rect_height/2)])
            .polygon(nSides=3, diameter=corner_cut_base, mode='s')
        )
    
        # Create 3D object
        plate = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(extrude_height)
            # Apply transformations
            .rotate((0,0,0), (0,0,1), -90)  # Rotate -90° around Z
            .translate((0.605354, -0.75, 0))  # Move to final position
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997616/gpt_generated.stl')
