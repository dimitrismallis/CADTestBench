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
        # Define parameters
        height = 60
        width = 40  # About 2/3 of height
        thickness = 10
        slot_width = 10
    
        # Step 1: Create base rectangle and extrude to form plate
        plate = cq.Workplane("XY").rect(width, height).extrude(thickness)
    
        # Step 2: Select front face (in YZ plane) and create slot
        # Front face is the one with normal in +X direction
        result = (
            plate
            .faces("+X")  # Select front face
            .workplane()  # Create workplane on front face
            .center(0, 0)  # Ensure we're at center
            .rect(slot_width, height)  # Create slot rectangle (full height)
            .cutBlind(-thickness)  # Cut through the entire thickness
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00996962/gpt_generated.stl')
