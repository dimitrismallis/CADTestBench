import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 30
        width1 = 20
        height1 = 8  # Base height
        height2 = 12  # Top height
        width2 = 15
        offset = 2  # Visual offset between tiers
        fillet_radius = 1.5
    
        # Create base rectangle with fillets
        result = (
            cq.Workplane("XY")
            .rect(length, width1)
            .extrude(height1)
            .edges("|Z").fillet(fillet_radius)
    
            # Create smaller rectangle on top with offset
            .faces(">Z").workplane(offset=offset)
            .rect(length, width2)
            .extrude(height2)
            .edges("|Z").fillet(fillet_radius)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00984833/gpt_generated.stl')
