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
        base_length = 0.440093  # x dimension
        base_width = 0.143395   # y dimension
        base_height = 0.143395  # z dimension
    
        wall_inner_length = 0.382387
        wall_inner_width = 0.0721321
        wall_height = 0.131228
    
        fillet_radius = 0.017381
    
        # Translation parameters
        translate_x = base_length/2 - 0.030417
        translate_y = base_width/2 - 0.030417 + 0.001564
        translate_z = base_height/2
    
        # Step 1: Create base
        base = cq.Workplane("XY").box(base_length, base_width, base_height, centered=(False, False, False))
    
        # Step 2: Create walls by extruding a rectangular frame
        # First create the outer rectangle
        outer_rect = cq.Workplane("XY", origin=(0, 0, base_height)).rect(base_length, base_width)
    
        # Create the inner rectangle (opening)
        inner_rect = cq.Workplane("XY", origin=(0, 0, base_height)).rect(wall_inner_length, wall_inner_width)
    
        # Create the wall profile by subtracting inner from outer
        wall_profile = outer_rect.cut(inner_rect)
    
        # Extrude the walls
        walls = wall_profile.extrude(wall_height)
    
        # Union the base and walls
        result = base.union(walls)
    
        # Apply fillets to inner vertical edges
        # Select vertical edges that are at the inner dimensions
        result = result.edges("|Z and (>Z[-2])").fillet(fillet_radius)
    
        # Translate to final position
        result = result.translate((translate_x, translate_y, translate_z))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998749/gpt_generated.stl')
