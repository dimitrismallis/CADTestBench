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
        length = 100.0  # long side
        width = 20.0    # short side
        height = 8.0    # extrusion height
        hole_d = 6.0    # hole diameter
        edge_margin = 10.0  # distance from each end to hole center
    
        # Create the long rectangle
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            # Select the top face and create holes near each end
            .faces(">Z").workplane()
            .rect(length - 2*edge_margin, 0, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00033624/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00033624/gpt_generated.step')
