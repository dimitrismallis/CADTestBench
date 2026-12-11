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
        # Calculate dimensions
        base_length = 0.75
        step_reduction = 0.25
        step_height = 0.5
        extrude_depth = 0.25
    
        # Step lengths
        step1_length = base_length              # 0.75
        step2_length = base_length - step_reduction      # 0.5
        step3_length = base_length - 2 * step_reduction  # 0.25
    
        # Create the side profile of the stepped structure
        # Coordinates for the closed shape (starting from bottom left, going clockwise)
        profile = (
            cq.Workplane("XY")
            .moveTo(0, 0)                                    # Bottom left corner
            .lineTo(step1_length, 0)                        # Bottom edge
            .lineTo(step1_length, step_height)              # Up to first step height
            .lineTo(step2_length, step_height)              # Left to second step start
            .lineTo(step2_length, 2 * step_height)          # Up to second step height
            .lineTo(step3_length, 2 * step_height)          # Left to third step start
            .lineTo(step3_length, 3 * step_height)          # Up to third step height
            .lineTo(0, 3 * step_height)                     # Left to top left
            .lineTo(0, 0)                                   # Down to start
        )
    
        # Close the wire and extrude
        result = profile.close().extrude(extrude_depth / 2, both=True)
    
        # Translate to the specified position
        result = result.translate((0.375, -0.25, -0.020659))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00682075/gpt_generated.stl')
