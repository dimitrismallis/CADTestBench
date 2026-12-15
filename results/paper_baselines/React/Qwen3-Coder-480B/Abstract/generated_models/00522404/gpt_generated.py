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
        base_length = 20.0
        base_width = 20.0
        base_height = 2.0  # extrusion along Y axis
    
        pillar_length = base_length
        pillar_width = base_width / 2.0
        pillar_height = 100.0  # extrusion along Y axis
    
        # Create the base square on XZ plane and extrude along Y axis
        base = cq.Workplane("XZ").rect(base_length, base_width).extrude(base_height)
    
        # Create the pillar (smaller rectangle) on XZ plane at the same location 
        # but offset it in Y so it sits on top of the base
        pillar = cq.Workplane("XZ", origin=(0, base_height, 0)).rect(pillar_length, pillar_width).extrude(pillar_height)
    
        # Combine both parts
        result = base.union(pillar)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00522404/gpt_generated.stl')
