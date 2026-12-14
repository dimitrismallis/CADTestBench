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
        # Define base dimensions
        base_height = 100
        base_width = 2 * base_height  # width is twice the height
    
        # Calculate hole dimensions
        hole_width = (5/12) * base_width
        hole_height = (7/10) * base_height
        extrude_depth = (1/4) * base_height
    
        # Calculate hole positions (symmetrical about vertical centerline)
        # Holes are placed horizontally with some spacing between them
        hole_spacing = (base_width - 2 * hole_width) / 3  # Spacing between holes and edges
    
        # Create the base rectangular solid
        result = cq.Workplane("XY").box(base_width, base_height, extrude_depth)
    
        # Cut the two symmetrical holes
        # First hole (left)
        result = result.faces(">Z").workplane().center(-hole_spacing - hole_width/2, 0).rect(hole_width, hole_height).cutBlind(-extrude_depth)
    
        # Second hole (right)
        result = result.faces(">Z").workplane().center(hole_spacing + hole_width/2, 0).rect(hole_width, hole_height).cutBlind(-extrude_depth)
    
        # Apply fillets to round the corners of the holes
        # Select edges of the holes and apply fillet
        result = result.edges("|Z and (>Y or <Y or >X or <X)").fillet(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997878/gpt_generated.stl')
