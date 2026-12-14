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
        # Dimensions in meters (converted to mm since CadQuery uses mm by default)
        column_length = 0.05 * 1000  # 50mm
        column_width = 0.4 * 1000    # 400mm (wider than horizontal section)
        horizontal_length = 1.175 * 1000  # 1175mm
        horizontal_width = 0.35 * 1000    # 350mm
        column_height = 0.725 * 1000  # 725mm
        horizontal_height = 0.025 * 1000  # 25mm
    
        # Create horizontal section
        horizontal = (
            cq.Workplane("XY")
            .box(horizontal_length, horizontal_width, horizontal_height, centered=(True, True, False))
        )
    
        # Create left column (wider than horizontal section)
        left_column = (
            cq.Workplane("XY")
            .box(column_length, column_width, column_height, centered=(True, True, False))
            .translate((-horizontal_length/2 + column_length/2, 0, 0))
        )
    
        # Create right column (wider than horizontal section)
        right_column = (
            cq.Workplane("XY")
            .box(column_length, column_width, column_height, centered=(True, True, False))
            .translate((horizontal_length/2 - column_length/2, 0, 0))
        )
    
        # Combine all parts
        result = horizontal.union(left_column).union(right_column)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00985066/gpt_generated.stl')
