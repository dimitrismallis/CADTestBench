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
        # --- Parameters ---
        height = 30.0         # Height of the box (Y)
        width = 2 * height    # Width of the box (X)
        base_thickness = 3.0  # Thickness of the base
        wall_thickness = 4.0  # Thickness of the walls
        wall_height = 25.0    # Height of the walls
        fillet_radius = 2.0   # Fillet radius for inside corners
    
        # --- Base ---
        base = (
            cq.Workplane("XY")
            .rect(width, height)
            .extrude(base_thickness)
        )
    
        # --- Walls Sketch ---
        # On top face, sketch two rectangles for wall profile
        wall_sketch = (
            cq.Sketch()
            .rect(width, height)
            .rect(width - 2*wall_thickness, height - 2*wall_thickness, mode="s")
            .reset()
            .vertices()  # Select all vertices (corners)
            .fillet(fillet_radius)
        )
    
        # --- Extrude Walls ---
        box_with_walls = (
            base
            .faces(">Z").workplane()
            .placeSketch(wall_sketch)
            .extrude(wall_height)
        )
    
        return box_with_walls
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998749/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998749/gpt_generated.step')
