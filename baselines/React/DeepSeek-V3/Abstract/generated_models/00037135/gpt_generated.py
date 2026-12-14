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
        # Create the 'h' shaped bench
        bench = (
            cq.Workplane("XY")
            # Left vertical post
            .rect(2, 10, centered=(False, True))
            # Right vertical post (offset by 8 units)
            .rect(2, 10, centered=(False, True)).translate((8, 0, 0))
            # Horizontal crossbar connecting the posts
            .rect(8, 2, centered=(False, True)).translate((2, 4, 0))
            # Combine all shapes into a single wire
            .toPending()
            # Extrude the 'h' shape to create the bench
            .extrude(30)
        )
        return bench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00037135/gpt_generated.stl')
