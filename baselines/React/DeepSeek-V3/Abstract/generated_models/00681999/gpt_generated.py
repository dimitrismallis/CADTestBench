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
        # Main rectangle dimensions
        rect_width = 30
        rect_height = 20  # 2/3 of width
    
        # Square cutout dimensions (1/3 of main rectangle size)
        square_size = 10
    
        # Create main rectangle and extrude first
        result = (
            cq.Workplane("XY")
            .rect(rect_width, rect_height)
            .extrude(5)  # Extrude to create 3D object first
            .faces(">Z").workplane()  # Now select top face
            .rect(rect_width, rect_height, forConstruction=True)  # Construction rectangle
            .vertices(">Y")  # Select top vertices (center of top edge)
            .rect(square_size, square_size)  # Add square cutout
            .translate((0, -square_size/2, 0))  # Move down by half square height
            .cutThruAll()  # Cut through entire depth
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681999/gpt_generated.stl')
