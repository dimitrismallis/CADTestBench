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
        # Parameters
        length = 60.0   # longer side (X)
        width = 20.0    # shorter side (Y)
        thickness = 5.0 # extrusion height
        hole_d = 4.0    # diameter of holes
        hole_count = 3
        edge_offset = 5.0  # distance from edge to hole centers
        spacing = (width - 2*edge_offset) / (hole_count - 1)  # even spacing
    
        # Create base plate
        plate = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(thickness)
        )
    
        # Create holes along the width, near one long edge (let's use -Y edge)
        holes = (
            plate
            .faces(">Z")
            .workplane()
            .pushPoints([
                (-(length/2) + edge_offset, -(width/2) + edge_offset + i*spacing)
                for i in range(hole_count)
            ])
            .hole(hole_d)
        )
    
        return holes
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997373/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997373/gpt_generated.step')
