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
        page_width = 100
        page_height = 150
        thickness = 5
        angle = 135  # Obtuse angle in degrees
    
        # Create workplane
        wp = cq.Workplane("XY")
    
        # Method: Create two rectangles that share an edge and form an angle
        # First, create a rectangle for the left page
        left_page = cq.Workplane("XY").rect(page_width, page_height).translate((-page_width/2, page_height/2, 0))
    
        # Create a rectangle for the right page
        right_page = cq.Workplane("XY").rect(page_width, page_height).translate((page_width/2, page_height/2, 0))
    
        # Rotate the right page to create the open book effect
        # Rotate around the top edge (along the Y-axis at the spine)
        right_page_rotated = right_page.rotate((0, 0, 0), (0, 0, 1), 180 - angle)
    
        # Combine both pages
        book = left_page.add(right_page_rotated)
    
        # Extrude to create the 3D object
        result = book.extrude(thickness)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681053/gpt_generated.stl')
