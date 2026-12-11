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
        # Create the base rectangular object
        base_length = 1.125
        base_width = 1.5
        base_height = 0.06
    
        # Create sketch for the base rectangle
        base_sketch = cq.Sketch().rect(base_length, base_width)
    
        # Extrude to create the 3D object
        base_object = cq.Workplane("XY").placeSketch(base_sketch).extrude(base_height)
    
        # Create the slot dimensions
        slot_length = 0.3825
        slot_width = 0.7575
        slot_depth = 0.03
    
        # Create sketch for the slot, centered on the top face
        slot_sketch = cq.Sketch().rect(slot_length, slot_width)
    
        # Work on the top face and place the slot sketch
        result = (base_object
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .placeSketch(slot_sketch)  # Place slot sketch (automatically centered)
                  .cutBlind(-slot_depth))  # Cut the slot to specified depth
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997580/gpt_generated.stl')
