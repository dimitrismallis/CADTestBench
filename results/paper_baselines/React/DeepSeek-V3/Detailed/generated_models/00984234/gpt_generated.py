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
        # Main dimensions
        main_length = 0.982759
        main_width = 0.124138
        cut_length = 0.444828
        cut_width = main_width  # Same as main width
        extrude_height = 0.827586
        height_adjust = 0.077586
    
        # Create and extrude main rectangle
        result = cq.Workplane("XY").rect(main_length, main_width).extrude(extrude_height)
    
        # Create workplane on bottom face for cuts
        result = result.faces("<Z").workplane()
    
        # Cut left bottom rectangle
        left_cut_pos = (-main_length/2 + cut_length/2, 0)
        result = result.moveTo(*left_cut_pos).rect(cut_length, cut_width).cutThruAll()
    
        # Cut right bottom rectangle
        right_cut_pos = (main_length/2 - cut_length/2, 0)
        result = result.moveTo(*right_cut_pos).rect(cut_length, cut_width).cutThruAll()
    
        # Adjust position (center width and adjust height)
        result = result.translate((0, 0, height_adjust - extrude_height/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00984234/gpt_generated.stl')
