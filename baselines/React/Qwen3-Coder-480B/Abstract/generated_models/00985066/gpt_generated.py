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
        # Define parameters for the upside-down table
        table_length = 120    # Length of the table
        table_width = 60      # Width of the table
        table_thickness = 10  # Thickness of the tabletop
    
        leg_width = 8         # Width of each leg
        leg_depth = 6         # Depth of each leg
        leg_height = 70       # Height of the legs
    
        # Create the tabletop
        result = cq.Workplane("XY").box(table_length, table_width, table_thickness)
    
        # Add the first leg on the left side
        result = (result.faces("<Z")  # Select bottom face
                  .workplane()
                  .center(-table_length/2 + leg_depth/2 + 5, -table_width/2 + leg_width/2 + 5)
                  .rect(leg_depth, leg_width)
                  .extrude(-leg_height))  # Extrude downward
    
        # Add the second leg on the right side
        result = (result.faces("<Z")  # Select bottom face again
                  .workplane()
                  .center(-table_length/2 + leg_depth/2 + 5, table_width/2 - leg_width/2 - 5)
                  .rect(leg_depth, leg_width)
                  .extrude(-leg_height))  # Extrude downward
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00985066/gpt_generated.stl')
