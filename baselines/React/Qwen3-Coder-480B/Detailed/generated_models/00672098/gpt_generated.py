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
        # Dimensions
        length = 0.337772
        width = 0.75
        height = 0.021792
        margin = 0.01816
    
        # Create the outer box
        outer_box = cq.Workplane("XY").box(length, width, height)
    
        # Calculate inner cut dimensions
        # Leave margin on sides and bottom to form U-shape opening at the top
        inner_length = length - 2 * margin
        inner_width = width - margin  # Leave margin at the bottom
    
        # Position the cut so the U opens at the top
        # The cut needs to be shifted upward to leave material at the bottom
        cut_position_y = margin / 2  # This positions the cut to leave equal margin at bottom
    
        # Select top face, create workplane, and cut the inner rectangle
        result = (outer_box
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .center(0, cut_position_y)  # Position the cut
                  .rect(inner_length, inner_width)  # Draw rectangle to cut
                  .cutThruAll())  # Cut through entire solid
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672098/gpt_generated.stl')
