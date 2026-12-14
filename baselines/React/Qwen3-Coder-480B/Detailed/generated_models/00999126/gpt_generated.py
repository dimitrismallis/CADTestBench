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
        base_length = 1.48234
        base_width = 0.413495
        base_height = 0.039009
    
        # Right cutout parameters
        right_cut_length = 0.147465
        right_cut_width = 0.183609
        right_cut_distance = 0.115044
    
        # Left cutout parameters 
        left_cut_length = 0.320737
        left_cut_width = 0.187173
        left_cut_distance = 0.101171
    
        # Translation parameters
        x_translation = 0.008832
        z_translation = base_height / 2  # Center vertically
    
        # Create base box
        result = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Calculate positions for both cutouts relative to center
        right_cut_x_pos = (base_length/2) - right_cut_distance - (right_cut_length/2)
        left_cut_x_pos = -(base_length/2) + left_cut_distance + (left_cut_length/2)
    
        # Create both cutouts using pushPoints
        result = (
            result
            .faces(">Z")  # Select top face
            .workplane()  # Start working on the face
            .pushPoints([(right_cut_x_pos, 0), (left_cut_x_pos, 0)])  # Push both positions
            .rect(right_cut_length, right_cut_width)  # This won't work correctly since we need different sizes
            .cutBlind(-base_height)  # Cut through the full height
        )
    
        # Need to handle different sized cutouts separately
        # Let's restart and do each cutout individually
    
        # Create base box
        result = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create right cutout
        right_cut_x_pos = (base_length/2) - right_cut_distance - (right_cut_length/2)
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(right_cut_x_pos, 0)
            .rect(right_cut_length, right_cut_width)
            .cutBlind(-base_height)
        )
    
        # Create left cutout
        left_cut_x_pos = -(base_length/2) + left_cut_distance + (left_cut_length/2)
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(left_cut_x_pos, 0)
            .rect(left_cut_length, left_cut_width)
            .cutBlind(-base_height)
        )
    
        # Apply translations
        result = result.translate((x_translation, 0, z_translation))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00999126/gpt_generated.stl')
