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
        # Table parameters
        table_length = 1200
        table_width = 800
        table_thickness = 20
    
        leg_size = 50
        leg_height = 700
    
        # Create the tabletop
        table = cq.Workplane("XY").box(table_length, table_width, table_thickness)
    
        # Define corner points for legs (relative to table center)
        # Adjust to align leg corners with table corners
        corner_points = [
            (table_length/2 - leg_size/2, table_width/2 - leg_size/2),
            (-table_length/2 + leg_size/2, table_width/2 - leg_size/2),
            (-table_length/2 + leg_size/2, -table_width/2 + leg_size/2),
            (table_length/2 - leg_size/2, -table_width/2 + leg_size/2)
        ]
    
        # Add legs at each corner
        result = (table
                  .faces("<Z")  # Bottom face
                  .workplane()
                  .pushPoints(corner_points)
                  .rect(leg_size, leg_size)
                  .extrude(-leg_height)
                 )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00001817/gpt_generated.stl')
