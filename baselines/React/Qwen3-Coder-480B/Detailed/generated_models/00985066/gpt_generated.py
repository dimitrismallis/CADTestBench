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
        # Convert meters to millimeters
        column_length = 50  # 0.05m
        column_width = 350  # 0.35m
        column_height = 725  # 0.725m
    
        horizontal_length = 1175  # 1.175m
        horizontal_width = 350  # 0.35m
        horizontal_height = 25  # 0.025m
    
        # Total height from bottom to top
        total_height = column_height + horizontal_height
    
        # Create horizontal section at the top, centered at origin
        horizontal_section = cq.Workplane("XY").box(horizontal_length, horizontal_width, horizontal_height, centered=(True, True, False)).translate((0, 0, column_height))
    
        # Calculate column positions (at the ends of the horizontal section)
        column_x_offset = (horizontal_length - column_length) / 2
    
        # Create left column
        left_column = cq.Workplane("XY").box(column_length, column_width, column_height, centered=(True, True, False)).translate((-column_x_offset, 0, 0))
    
        # Create right column
        right_column = cq.Workplane("XY").box(column_length, column_width, column_height, centered=(True, True, False)).translate((column_x_offset, 0, 0))
    
        # Union all parts together
        result = horizontal_section.union(left_column).union(right_column)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00985066/gpt_generated.stl')
