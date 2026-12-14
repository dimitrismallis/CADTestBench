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
        main_length = 0.982759
        main_width = 0.124138
        cut_length = 0.444828
        extrude_height = 0.827586
        height_adjustment = 0.077586
    
        # Create sketch with main rectangle and two side cutouts
        sketch = (
            cq.Sketch()
            .rect(main_length, main_width)  # Main rectangle
            .reset()
            # Cut out left rectangle (positioned at the left side)
            .push([(-main_length/2 + cut_length/2, 0)])  # Centered in Y, positioned on left edge in X
            .rect(cut_length, main_width, mode='s')
            .reset()
            # Cut out right rectangle (positioned at the right side)
            .push([(main_length/2 - cut_length/2, 0)])  # Centered in Y, positioned on right edge in X
            .rect(cut_length, main_width, mode='s')
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_height)
    
        # Translate to adjust height by 0.077586 units
        result = result.translate((0, 0, height_adjustment/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00984234/gpt_generated.stl')
