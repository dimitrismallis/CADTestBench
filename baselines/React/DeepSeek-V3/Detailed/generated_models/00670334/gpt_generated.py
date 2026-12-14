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
        # Create base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(0.75, 0.4)  # Create rectangle with given dimensions
            .extrude(0.2375)  # Extrude to specified height
            .faces(">Z")      # Select top face
            .workplane()      # Create workplane on top face
            .hole(0.11875)    # Add centered hole with specified diameter
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670334/gpt_generated.stl')
