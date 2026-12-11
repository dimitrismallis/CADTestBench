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
        # Create the main pipe (hollow cylinder)
        pipe_outer = cq.Workplane("XY").cylinder(50, 20)  # height 50, radius 20
        pipe_inner = cq.Workplane("XY").cylinder(50, 15)  # height 50, radius 15
        hollow_pipe = pipe_outer.cut(pipe_inner)
    
        # Create a larger wedge to cut out a 120-degree sector
        wedge = (
            cq.Workplane("XY")
            .wedge(60, 50, 50, 0, 0, 25, 0, 25)  # larger dimensions for 120° cut
            .rotate((0,0,0), (0,0,1), 60)  # rotate to center the wider cut
        )
    
        # Cut the wedge from the hollow pipe
        open_pipe = hollow_pipe.cut(wedge)
    
        # Add fillets to the vertical edges
        open_pipe = (
            open_pipe
            .edges("|Z")  # select all vertical edges
            .fillet(2)  # add fillet
        )
    
        return open_pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00995686/gpt_generated.stl')
