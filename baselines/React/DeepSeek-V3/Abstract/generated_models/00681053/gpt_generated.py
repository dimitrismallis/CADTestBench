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
        # Parameters
        book_width = 100  # width of each book cover
        book_height = 150  # height of the book
        book_thickness = 5  # thickness of the covers
        open_angle = 120  # angle between covers in degrees
    
        # Create first cover (lying flat on XY plane)
        cover1 = (
            cq.Workplane("XY")
            .rect(book_width, book_height)
            .extrude(book_thickness)
        )
    
        # Create second cover rotated by open_angle
        cover2 = (
            cq.Workplane("XY")
            .rect(book_width, book_height)
            .extrude(book_thickness)
            .rotate((0, 0, 0), (0, 1, 0), open_angle)
        )
    
        # Combine both covers into a single solid
        book = cover1.union(cover2)
    
        return book
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681053/gpt_generated.stl')
