import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Convert inches to mm
        inner_dia = 0.70248 * 25.4
        outer_dia = 0.825 * 25.4
        pipe_height = 0.75 * 25.4
        flange_height = 0.01125 * 25.4
    
        # Create solid pipe with flange
        solid_pipe = (
            cq.Workplane("XY")
            .circle(outer_dia/2)
            .extrude(flange_height)  # Flange
            .faces(">Z")
            .workplane()
            .circle(outer_dia/2)
            .extrude(pipe_height - flange_height)  # Main pipe
        )
    
        # Create hollow section
        hollow = (
            cq.Workplane("XY")
            .circle(inner_dia/2)
            .extrude(pipe_height)  # Goes through both flange and pipe
        )
    
        # Cut hollow section from solid pipe
        pipe = solid_pipe.cut(hollow)
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00039012/gpt_generated.stl')
