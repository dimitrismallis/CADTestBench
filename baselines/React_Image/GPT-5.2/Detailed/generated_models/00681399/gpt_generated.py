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
        # Parameters (units as given)
        block_len = 0.990099
        block_wid = 0.415842
        block_h   = 0.990099
    
        hole_d = 0.471867
    
        pipe_outer_d = 0.517113
        pipe_h       = 0.334158
    
        translation = (0.0, -0.207921, 0.025308)
    
        # Base block
        base = cq.Workplane("XY").box(block_len, block_wid, block_h, centered=True)
    
        # Cut the hole from the top face (cut through the entire block)
        base_with_hole = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(hole_d)  # through-hole by default
        )
    
        # Add hollow pipe (annulus) on same top surface
        pipe = (
            base_with_hole
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(pipe_outer_d / 2.0)
            .circle(hole_d / 2.0)
            .extrude(pipe_h, combine=True)
        )
    
        # Final translation
        final_result = pipe.translate(translation)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681399/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681399/gpt_generated.step')
