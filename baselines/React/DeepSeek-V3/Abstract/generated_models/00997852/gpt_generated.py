import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define all parameters at the top
        base_width = 60
        base_length = 80
        base_height = 15
        base_fillet = 5
    
        top_width = 40
        top_length = 60
        top_height = 25
        top_chamfer = 2
    
        # Create base tier with fillets
        result = (
            cq.Workplane("XY")
            .rect(base_width, base_length)
            .extrude(base_height)
            .edges("|Z").fillet(base_fillet)  # Fillet vertical edges
        )
    
        # Create top tier with chamfers
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(top_width, top_length)
            .extrude(top_height)
            .edges(">Z").chamfer(top_chamfer)  # Chamfer top edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997852/gpt_generated.stl')
