import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the side profile using Sketch API with centered steps
        profile = (
            cq.Sketch()
            # Base rectangle (largest)
            .rect(100, 20)
            # Second step (medium size) centered on base
            .rect(70, 15, mode='a').moved(cq.Vector(0, 20))
            # Third step (smallest) centered on second step
            .rect(40, 10, mode='a').moved(cq.Vector(0, 35))
        )
    
        # Create the basic pedestal shape
        pedestal = cq.Workplane("XY").placeSketch(profile).extrude(80)
    
        # Add fillets to vertical edges
        pedestal = pedestal.edges("|Z").fillet(3)
    
        # Add smaller fillets to top edges
        pedestal = pedestal.faces(">Z").edges().fillet(1)
    
        return pedestal
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00682075/gpt_generated.stl')
