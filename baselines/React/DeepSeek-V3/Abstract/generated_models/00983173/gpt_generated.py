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
        # Create square base with fillets
        square = (
            cq.Workplane("XY")
            .rect(60, 60)  # Larger square for better proportions
            .extrude(8)    # Thicker base
            .edges("|Z")
            .fillet(2)     # Rounded edges
        )
    
        # Add four corner holes
        square = (
            square.faces(">Z").workplane()
            .rect(50, 50, forConstruction=True)  # Larger construction rectangle
            .vertices()  # Select all four corners
            .hole(4)     # Slightly larger holes (4mm)
        )
    
        # Create hollow cylinder that clearly intersects the square
        cylinder = (
            cq.Workplane("XY")
            .workplane(offset=-15)  # Start well below the square
            .circle(20)             # Larger outer diameter
            .circle(15)             # Inner diameter
            .extrude(40)            # Extrude well through the square
        )
    
        # Combine the parts
        final_result = square.add(cylinder)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00983173/gpt_generated.stl')
