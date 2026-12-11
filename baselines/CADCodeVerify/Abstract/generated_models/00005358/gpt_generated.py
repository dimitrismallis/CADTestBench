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
        # Parameters for the ring
        outer_diameter = 20.0  # mm
        inner_diameter = 16.0  # mm
        thickness = 4.0        # mm (height along Z)
    
        # Create the outer cylinder
        ring = (
            cq.Workplane("XY")
            .cylinder(thickness, outer_diameter / 2)
            # Cut the inner hole
            .faces(">Z").workplane()
            .hole(inner_diameter)
        )
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00005358/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00005358/gpt_generated.step')
