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
        # Define dimensions
        length = 0.70588
        width = 0.40809
        height = 0.22059
        fillet_radius = 0.08
    
        # Create box centered at origin
        box = cq.Workplane("XY").box(length, width, height)
    
        # Apply fillet to vertical edges (parallel to Z-axis)
        filleted_box = box.edges("|Z").fillet(fillet_radius)
    
        # Translate so that base is at Z=0 (move up by half the height)
        translated_box = filleted_box.translate((0, 0, height/2))
    
        return translated_box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00004154/gpt_generated.stl')
