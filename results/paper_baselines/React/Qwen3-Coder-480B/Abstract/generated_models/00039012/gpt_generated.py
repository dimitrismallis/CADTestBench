import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define parameters
        pipe_length = 50.0
        pipe_outer_diameter = 20.0
        pipe_inner_diameter = 16.0
        flange_thickness = 1.0
        flange_outer_diameter = 24.0
    
        # Create the pipe body
        pipe = (
            cq.Workplane("XY")
            .circle(pipe_outer_diameter/2)  # Outer circle
            .extrude(pipe_length)           # Extrude to create solid cylinder
        )
    
        # Make it hollow by cutting the inner cylinder
        pipe_hollow = (
            pipe.faces(">Z")
            .workplane()
            .circle(pipe_inner_diameter/2)
            .cutThruAll()
        )
    
        # Create flange at bottom end (Z=0)
        # Flange is a disk with outer diameter larger than pipe and same inner diameter
        flange = (
            cq.Workplane("XY")
            .circle(flange_outer_diameter/2)  # Outer circle of flange
            .circle(pipe_inner_diameter/2)    # Inner circle (same as pipe)
            .extrude(flange_thickness)        # Very thin extrusion
        )
    
        # Combine pipe and flange
        result = pipe_hollow.union(flange)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00039012/gpt_generated.stl')
