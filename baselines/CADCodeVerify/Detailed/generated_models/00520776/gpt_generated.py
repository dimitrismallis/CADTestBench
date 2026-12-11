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
        outer_diameter = 1.5
        outer_radius = outer_diameter / 2
        height = 0.381001
        hole_diameter = 0.060198
        hole_radius = hole_diameter / 2
    
        # Create the outer cylinder
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # Cut the central hole
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(hole_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520776/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520776/gpt_generated.step')
