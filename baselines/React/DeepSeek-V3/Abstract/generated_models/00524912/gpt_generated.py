import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the larger rectangle in XY plane (100x50x10)
        larger_rect = (
            cq.Workplane("XY")
            .rect(100, 50)
            .extrude(10)
        )
    
        # Create the smaller rectangle in YZ plane (50x25x20)
        # Position it centered on the larger rectangle's edge
        smaller_rect = (
            cq.Workplane("YZ")
            .rect(25, 50)  # Note: YZ plane swaps width/height vs XY
            .extrude(20)
            .translate((50, 0, 0))  # Move to edge of larger rect and center vertically
        )
    
        # Combine both parts
        final_result = larger_rect.union(smaller_rect)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00524912/gpt_generated.stl')
