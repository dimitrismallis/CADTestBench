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
        outer_d = 1.0  # Arbitrary outer diameter, must be > largest hole
        h1 = 0.242143
        h2 = 0.321568
        id1 = 0.332143
        id2 = 0.728571
    
        # First half: smaller hole
        pipe1 = (
            cq.Workplane("XY")
            .circle(outer_d / 2)
            .circle(id1 / 2)
            .extrude(h1)
        )
    
        # Second half: larger hole, stacked on top
        pipe2 = (
            cq.Workplane("XY", origin=(0, 0, h1))
            .circle(outer_d / 2)
            .circle(id2 / 2)
            .extrude(h2)
        )
    
        # Combine both segments
        result = pipe1.union(pipe2)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039681/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039681/gpt_generated.step')
