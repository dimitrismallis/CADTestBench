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
        base_length = 100
        base_width = 60
        base_height = 2
    
        column_length = 10
        column_width = 10
        column_height = 30
    
        # Create the base rectangle and extrude it
        result = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Add first column at one end (positive X) extending downward
        column_pos_x = (base_length - column_length) / 2
        result = result.faces("<Z").workplane().center(column_pos_x, 0).rect(column_length, column_width).extrude(-column_height)
    
        # Add second column at the other end (negative X) extending downward
        result = result.faces("<Z").workplane().center(-column_pos_x, 0).rect(column_length, column_width).extrude(-column_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997677/gpt_generated.stl')
