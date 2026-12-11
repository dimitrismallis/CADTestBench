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
        base_size = 1.5
        height = 0.023438
        margin = 0.05625
    
        # Calculate smaller square size
        top_size = base_size - 2 * margin  # Reduce by margin on both sides
    
        # Create the base square
        base = cq.Workplane("XY").rect(base_size, base_size).extrude(height)
    
        # Create the smaller top square and position it on top of the base
        top = cq.Workplane("XY", origin=(0, 0, height)).rect(top_size, top_size).extrude(height)
    
        # Combine both parts
        result = base.union(top)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00676218/gpt_generated.stl')
