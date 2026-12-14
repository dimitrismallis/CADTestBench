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
        base_width = 50
        base_height = 30
        cutout_width = 8
        cutout_height = 5
        extrude_depth = 2
    
        # Create the base sketch
        s = cq.Sketch().rect(base_width, base_height)
    
        # Add cutouts at bottom left and bottom right corners
        # Bottom left cutout
        s = s.push([(-base_width/2 + cutout_width/2, -base_height/2 + cutout_height/2)])
        s = s.rect(cutout_width, cutout_height, mode='s')
    
        # Bottom right cutout
        s = s.reset().push([(base_width/2 - cutout_width/2, -base_height/2 + cutout_height/2)])
        s = s.rect(cutout_width, cutout_height, mode='s')
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00984234/gpt_generated.stl')
