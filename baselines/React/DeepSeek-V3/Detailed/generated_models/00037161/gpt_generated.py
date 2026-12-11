import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base square
        result = cq.Workplane("XY").box(1.5, 1.5, 0.0255)
    
        # Add centered rectangular cutout
        result = (result.faces(">Z").workplane()
                  .rect(0.12, 0.24)  # Smaller rectangle dimensions
                  .cutThruAll())     # Cut through entire thickness
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00037161/gpt_generated.stl')
