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
        # Create base cylinder - large diameter (40mm), short height (15mm)
        base_cyl = cq.Workplane("XY").cylinder(height=15, radius=40)
    
        # Create second cylinder - smaller diameter (20mm), taller height (50mm)
        top_cyl = (
            base_cyl.faces("<Z")
            .workplane()
            .cylinder(height=50, radius=20)
        )
    
        # Combine cylinders
        combined = base_cyl.union(top_cyl)
    
        # Add fillet at the junction between cylinders
        final_result = (
            combined
            .faces(">Z[-2]")  # Select the top face of the base cylinder
            .edges()          # Select all edges of this face
            .fillet(5)        # Apply fillet to the circular edge
        )
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00005161/gpt_generated.stl')
