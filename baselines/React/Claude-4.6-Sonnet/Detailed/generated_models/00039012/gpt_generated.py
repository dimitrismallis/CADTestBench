import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions (in inches)
        inner_dia = 0.70248   # inner bore diameter
        inner_rad = inner_dia / 2.0  # 0.35124
    
        flange_dia = 0.825    # flange outer diameter
        flange_rad = flange_dia / 2.0  # 0.4125
    
        pipe_height = 0.75    # total pipe height
        flange_height = 0.01125  # flange thickness (very thin)
    
        # Pipe body outer radius - give a reasonable wall thickness
        # Wall = (flange_dia - inner_dia) / 2 would make pipe OD = flange OD
        # Instead, let's use a modest wall thickness
        wall_thickness = 0.03  # ~0.76mm wall
        pipe_body_rad = inner_rad + wall_thickness  # ~0.38124 inches
    
        # Build the flange: solid disk at base, outer=flange_rad, height=flange_height
        flange = (
            cq.Workplane("XY")
            .circle(flange_rad)
            .extrude(flange_height)
        )
    
        # Build the pipe body: solid cylinder from z=0 to z=pipe_height
        pipe_body = (
            cq.Workplane("XY")
            .circle(pipe_body_rad)
            .extrude(pipe_height)
        )
    
        # Union flange and pipe body
        combined = flange.union(pipe_body)
    
        # Cut the inner bore through everything
        result = (
            combined
            .faces("<Z")
            .workplane()
            .circle(inner_rad)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00039012/gpt_generated.stl')
