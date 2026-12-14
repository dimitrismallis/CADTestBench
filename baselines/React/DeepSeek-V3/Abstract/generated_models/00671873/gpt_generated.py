import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define dimensions
        base_width = 80  # width of the base rectangle
        base_height = 15  # height of base step
        top_width = 50    # width of top rectangle
        top_height = 25   # height of top step
        depth = 60        # extrusion depth (Y-axis)
        fillet_radius = 5 # edge rounding radius
    
        # Create the side profile on XZ plane
        profile = (
            cq.Workplane("XZ")
            .moveTo(-base_width/2, 0)  # start at bottom left corner
            .hLine(base_width)         # draw base width
            .vLine(base_height)        # draw base height
            .hLine((top_width-base_width)/2)  # transition to top step
            .vLine(top_height)         # draw top height
            .hLine(-top_width)         # draw top width
            .vLine(-top_height)        # back down to base
            .hLine((top_width-base_width)/2)  # complete the profile
            .close()                   # close the wire
        )
    
        # Extrude centered along Y-axis and add fillets
        pedestal = (
            profile
            .extrude(depth, both=True)  # extrude symmetrically in both Y directions
            .edges("|Y").fillet(fillet_radius)  # round vertical edges
            .edges("|Z").fillet(fillet_radius)  # round horizontal edges
        )
    
        return pedestal
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00671873/gpt_generated.stl')
