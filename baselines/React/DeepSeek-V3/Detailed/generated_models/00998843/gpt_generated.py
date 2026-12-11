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
        # Base rectangle dimensions
        base_length = 0.5
        base_width = 0.75
        base_height = 0.15
    
        # Top rectangle dimensions
        top_length = 0.5
        top_width = 0.35
        top_height = 0.15
    
        # Hole dimensions
        hole_diameter = 0.2
    
        # Create base rectangle centered at origin
        base = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # Calculate offset to position top rectangle at one end
        y_offset = (base_width - top_width) / 2
    
        # Create top rectangle
        model = (
            base
            .faces(">Z")
            .workplane()
            .transformed(offset=(0, y_offset, 0))
            .rect(top_length, top_width)
            .extrude(top_height)
        )
    
        # Create centered hole through both levels (true center at 0,0)
        model = (
            model
            .faces(">Z")
            .workplane()
            .hole(hole_diameter, base_height + top_height)
        )
    
        # Calculate total model dimensions for centering
        total_height = base_height + top_height
        total_width = base_width
        total_length = base_length
    
        # Move entire model to center at origin
        model = model.translate((0, 0, -total_height/2))
    
        return model
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00998843/gpt_generated.stl')
