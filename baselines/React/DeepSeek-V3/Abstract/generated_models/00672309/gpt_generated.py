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
        # Main parameters
        outer_radius = 20
        inner_radius = outer_radius / 2
        height = 10
        channel_size = 5
        fillet_radius = 1
    
        # Create main cylinder
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # Add central hole
        result = (
            result.faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        # Add side channel - positioned to be flush with cylinder surface
        result = (
            result.faces(">Z")
            .workplane()
            .moveTo(outer_radius - channel_size/2, 0)
            .rect(channel_size, channel_size)
            .cutThruAll()
        )
    
        # Add fillets to channel edges
        result = (
            result
            .edges("|Z and >X")
            .fillet(fillet_radius)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672309/gpt_generated.stl')
