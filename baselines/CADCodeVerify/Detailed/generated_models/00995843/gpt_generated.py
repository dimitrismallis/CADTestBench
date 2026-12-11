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
        # Parameters
        base_diameter = 0.567213
        base_height = 0.5625
        top_diameter = 0.266022
        top_height = 0.1875
    
        # Create base cylinder
        result = (
            cq.Workplane("XY")
            .circle(base_diameter / 2)
            .extrude(base_height)
        )
    
        # Create top tier
        result = (
            result
            .faces(">Z").workplane()
            .circle(top_diameter / 2)
            .extrude(top_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00995843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00995843/gpt_generated.step')
