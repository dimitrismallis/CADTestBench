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
        # Outer dimensions
        outer_size = 0.23077
        # Inner dimensions (subtract 2 * padding from each side)
        padding = 0.023077
        inner_size = outer_size - 2 * padding  # = 0.18462
    
        # Extrusion length along Y-axis
        extrude_length = 0.75
    
        # Step 1: Create outer square in XZ plane and extrude along Y-axis
        outer = (
            cq.Workplane("XZ")
            .rect(outer_size, outer_size)
            .extrude(extrude_length)
        )
    
        # Step 2: Create inner square (hole) in XZ plane and cut through
        result = (
            outer
            .faces("<Y")
            .workplane()
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00037494/gpt_generated.stl')
