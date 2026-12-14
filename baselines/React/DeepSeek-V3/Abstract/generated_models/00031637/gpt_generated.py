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
        # Main prism dimensions
        main_length = 100
        main_width = 20
        main_height = 40
    
        # Create main rectangular prism
        main_prism = cq.Workplane("XY").box(main_length, main_width, main_height)
    
        # Calculate cutout dimensions with 5mm margin
        cutout_length = main_length / 4
        cutout_width = main_width - 5  # Slightly narrower than main prism
        cutout_height = main_height * 0.75  # 3/4 of main height
    
        # Position cutout flush with right edge of main prism
        cutout_position = (main_length/2 - cutout_length/2, 0, 0)
    
        # Create cutout prism and subtract from main prism
        result = (
            main_prism
            .cut(
                cq.Workplane("XY")
                .transformed(offset=cutout_position)
                .box(cutout_length, cutout_width, cutout_height)
            )
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00031637/gpt_generated.stl')
