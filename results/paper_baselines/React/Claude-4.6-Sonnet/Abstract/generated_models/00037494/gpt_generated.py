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
        outer_size = 40.0      # outer square side length
        inner_size = 30.0      # inner square side length (slightly smaller)
        pipe_length = 100.0    # length along Y-axis
    
        # Step 1: Create outer square in X-Z plane and extrude along Y-axis
        outer = (
            cq.Workplane("XZ")
            .rect(outer_size, outer_size)
            .extrude(pipe_length)
        )
    
        # Step 2: Create inner square in X-Z plane and cut through the solid
        # The extrude goes in the +Y direction by default, so we use cutThruAll
        result = (
            outer
            .faces("<Y")
            .workplane()
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00037494/gpt_generated.stl')
