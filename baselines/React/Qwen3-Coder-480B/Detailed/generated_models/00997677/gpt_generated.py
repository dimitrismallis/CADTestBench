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
        base_length = 1.5
        base_width = 0.75
        base_height = 0.034954
    
        column_length = 0.35911
        column_width = 0.581568
        column_height = 0.699153
        margin = 0.055864
    
        # Create the base rectangle
        result = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Calculate positions for columns (with margin from edges)
        # Columns are placed at each end along the length axis
        column_x_pos = (base_length - column_length) / 2 - margin
    
        # Add columns on top of the base
        result = (result.faces(">Z")
                  .workplane()
                  .pushPoints([(column_x_pos, 0), (-column_x_pos, 0)])
                  .rect(column_length, column_width)
                  .extrude(column_height))
    
        # Translate the entire assembly so that the bottom of columns aligns with Z=0
        # We need to move down by the column height since columns extend upward from the base top
        # The base top is at Z=base_height, so we move down by (base_height + column_height) 
        # to get column bottoms at Z=0
        total_translate = base_height + column_height
        result = result.translate((0, 0, -total_translate))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997677/gpt_generated.stl')
