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
        # Convert all dimensions to mm (CadQuery default units)
        outer_dim = 60  # 0.06m = 60mm
        padding = 4.5    # 0.0045m = 4.5mm
        height = 750     # 0.75m = 750mm
    
        # Calculate inner dimensions
        inner_dim = outer_dim - 2*padding
    
        # Create the pipe by making both rectangles before extrusion
        pipe = (
            cq.Workplane("XY")
            .rect(outer_dim, outer_dim)  # Outer rectangle
            .rect(inner_dim, inner_dim)  # Inner rectangle
            .extrude(height, combine=False)  # Extrude both profiles to create pipe
        )
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670259/gpt_generated.stl')
