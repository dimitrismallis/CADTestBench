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
        large_diameter = 0.059646
        large_height = 0.750036
        small_diameter = large_diameter / 2  # 0.029823
        small_height = large_height * 5      # 3.75018
    
        # Create the large cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(large_height, large_diameter / 2)
        )
    
        # Attach the smaller, longer cylinder to the bottom face
        result = (
            result
            .faces("<Z").workplane()
            .cylinder(small_height, small_diameter / 2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521217/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521217/gpt_generated.step')
