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
        # Define dimensions
        main_length = 1.5
        main_width = 0.413793
        main_height = 0.031034
    
        # Calculate cutout dimensions
        cutout_length = (main_length - 1.28276) / 2  # 0.10862
        cutout_width = main_width - 0.31034          # 0.103453
        fillet_radius = 0.025
    
        # Create the main rectangular plate
        plate = cq.Workplane("XY").box(main_length, main_width, main_height, centered=(True, True, False))
    
        # Create first cutout sketch with filleted corners
        # Fillet corners at ends of the longer edges (top and bottom edges)
        cutout1_sketch = (
            cq.Sketch()
            .rect(cutout_length, cutout_width)
            .reset()
            .vertices(">X and >Y")  # Right-top corner
            .fillet(fillet_radius)
            .reset()
            .vertices(">X and <Y")  # Right-bottom corner
            .fillet(fillet_radius)
        )
    
        # Create second cutout sketch with filleted corners
        cutout2_sketch = (
            cq.Sketch()
            .rect(cutout_length, cutout_width)
            .reset()
            .vertices("<X and >Y")  # Left-top corner
            .fillet(fillet_radius)
            .reset()
            .vertices("<X and <Y")  # Left-bottom corner
            .fillet(fillet_radius)
        )
    
        # Position the cutouts at the ends of the main plate
        result = (
            plate
            # First cutout on the left end
            .faces(">Z")
            .workplane()
            .center(-main_length/2 + cutout_length/2, 0)
            .placeSketch(cutout1_sketch)
            .cutBlind(-main_height)
            # Second cutout on the right end
            .faces(">Z")
            .workplane()
            .center(main_length/2 - cutout_length/2, 0)
            .placeSketch(cutout2_sketch)
            .cutBlind(-main_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998088/gpt_generated.stl')
