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
        base_radius = 20
        base_height = 10
        hole_diameter = 3
        hole_spacing = 20  # distance between holes (center to center)
    
        # Create base cylinder
        result = (
            cq.Workplane("XY")
            .circle(base_radius)
            .extrude(base_height)
        )
    
        # Add four holes in a square pattern on the top face
        result = (
            result
            .faces(">Z").workplane()
            .rect(hole_spacing, hole_spacing, forConstruction=True)
            .vertices()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00034243/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00034243/gpt_generated.step')
