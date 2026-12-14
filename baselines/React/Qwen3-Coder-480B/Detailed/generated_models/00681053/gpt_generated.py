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
        # Define page dimensions
        page_length = 0.46077
        page_width = 0.75
        page_height = 0.048077
    
        # Create the first page with its left edge at x=0
        page1 = (
            cq.Workplane("XY")
            .box(page_length, page_width, page_height, centered=(False, True, True))
            .translate((0, 0, 0))
        )
    
        # Create the second page and rotate it to form an open book
        # The angle between pages should be obtuse (>90°)
        opening_angle = 120  # Degrees between the pages
    
        page2 = (
            cq.Workplane("XY")
            .box(page_length, page_width, page_height, centered=(False, True, True))
            .rotate((0, -page_width/2, 0), (0, page_width/2, 0), opening_angle)
        )
    
        # Combine both pages
        book = page1.union(page2)
    
        return book
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681053/gpt_generated.stl')
