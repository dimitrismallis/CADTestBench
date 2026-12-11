import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Step 1: Create the main rectangular block
        # Length=0.75, Width=0.5, Height=0.75
        main_block = cq.Workplane("XY").box(0.75, 0.5, 0.75)
    
        # Step 2: Create the cutout from the top face
        # The cutout rectangle is 0.25 (length) x 0.5 (width, full depth of block)
        # Positioned in the middle (centered in X), aligned with the top edge
        # Cut 0.25 units deep from the top
        result = (
            main_block
            .faces(">Z")          # Select top face
            .workplane()          # Create workplane on top face
            .rect(0.25, 0.5)      # Sketch the cutout rectangle (centered on top face)
            .cutBlind(0.25)       # Cut 0.25 units deep downward
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00682073/gpt_generated.stl')
