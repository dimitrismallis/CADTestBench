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
        # Define table dimensions
        table_length = 120.0
        table_width = 60.0
        table_thickness = 10.0
    
        # Leg dimensions (leg length = 1/3 of table length)
        leg_length = table_length / 3.0  # 40mm
        leg_width = 10.0
        leg_height = 70.0
    
        # Create the table surface
        table = cq.Workplane("XY").box(table_length, table_width, table_thickness)
    
        # Position for legs - they should be at the ends of the table
        # Left leg - positioned at the left end
        left_leg = (cq.Workplane("XY")
                    .center(-table_length/2 + leg_length/2, 0)
                    .box(leg_length, leg_width, leg_height)
                    .translate((0, 0, -leg_height/2 - table_thickness/2)))
    
        # Right leg - positioned at the right end
        right_leg = (cq.Workplane("XY")
                     .center(table_length/2 - leg_length/2, 0)
                     .box(leg_length, leg_width, leg_height)
                     .translate((0, 0, -leg_height/2 - table_thickness/2)))
    
        # Combine all parts
        result = table.union(left_leg).union(right_leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00009307/gpt_generated.stl')
