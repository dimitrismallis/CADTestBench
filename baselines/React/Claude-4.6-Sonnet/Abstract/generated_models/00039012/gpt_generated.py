import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        pipe_inner_radius = 10.0    # inner bore radius
        pipe_outer_radius = 14.0    # outer pipe wall radius
        pipe_height = 80.0          # total pipe length
    
        flange_outer_radius = 24.0  # flange outer radius
        flange_thickness = 3.0      # very thin flange
    
        # Step 1: Create the pipe body
        # Positive extrusion for the pipe outer wall
        pipe = (
            cq.Workplane("XY")
            .circle(pipe_outer_radius)
            .extrude(pipe_height)
        )
    
        # Step 2: Add the thin flange at the bottom (Z=0 end)
        # Positive extrusion for the outer flange circle (thin disk at base)
        flange = (
            cq.Workplane("XY")
            .circle(flange_outer_radius)
            .extrude(flange_thickness)
        )
    
        # Step 3: Union pipe and flange
        result = pipe.union(flange)
    
        # Step 4: Cut the hollow bore through the entire assembly
        # Negative extrusion (cut) using the inner circle through the full height
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(pipe_inner_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00039012/gpt_generated.stl')
