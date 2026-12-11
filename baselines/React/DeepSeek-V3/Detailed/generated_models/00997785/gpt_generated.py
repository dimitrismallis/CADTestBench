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
        # Create hexagonal base - using side length directly as radius
        hexagon = (
            cq.Workplane("XY")
            .polygon(6, 1.50001)  # Regular hexagon radius = side length
            .extrude(0.409382)
        )
    
        # Create square top
        result = (
            hexagon.faces(">Z").workplane()  # Workplane on top of hexagon
            .rect(0.867904, 0.867904)  # Create square
            .rotate((0, 0, 0), (0, 0, 1), 45)  # Rotate square by 45 degrees
            .extrude(0.272921)  # Extrude square upwards
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997785/gpt_generated.stl')
