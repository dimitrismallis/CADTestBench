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
        # Create the rectangular base with specified dimensions
        result = (
            cq.Workplane("XY")
            .rect(0.75, 0.4)
            .extrude(0.2375)
        )
    
        # Add a circular hole through the center
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(0.11875 / 2)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670334/gpt_generated.stl')
