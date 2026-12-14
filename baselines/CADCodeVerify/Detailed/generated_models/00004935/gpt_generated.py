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
        base_diameter = 1.5
        base_height = 0.114796
        top_diameter = 1.17857
        top_height = 0.306123
    
        # Create base cylinder
        base = cq.Workplane("XY").circle(base_diameter / 2).extrude(base_height)
    
        # Create top cylinder and move it up
        top = (
            cq.Workplane("XY")
            .circle(top_diameter / 2)
            .extrude(top_height)
            .translate((0, 0, base_height))
        )
    
        # Combine both cylinders
        result = base.add(top)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00004935/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00004935/gpt_generated.step')
