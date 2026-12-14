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
        # Parameters
        main_length = 0.636792   # X direction
        main_width = 0.56638     # Y direction
    
        tab_length = 0.636792 + 0.113207 * 2  # = 0.863206, X direction
        tab_width = 0.141509     # Y direction
    
        height = 0.099057
        hole_diameter = 0.318396
        hole_radius = hole_diameter / 2
    
        # The main rectangle centered at origin
        # The tabs are on the top and bottom (±Y sides), connected at center of longer edges
        # Longer edges are along X (length 0.636792), so top/bottom edges
        # Tabs extend outward in Y direction from top and bottom
    
        # Tab Y positions: centered on top/bottom edges of main rectangle
        # Top edge of main rect is at y = main_width/2
        # Tab extends from y = main_width/2 to y = main_width/2 + tab_width
        # Tab center Y = main_width/2 + tab_width/2
    
        tab_y_top = main_width / 2 + tab_width / 2
        tab_y_bottom = -(main_width / 2 + tab_width / 2)
    
        # Create the combined profile using a sketch approach
        # Main rectangle
        main_rect = (
            cq.Workplane("XY")
            .rect(main_length, main_width)
        )
    
        # Top tab
        top_tab = (
            cq.Workplane("XY")
            .center(0, tab_y_top)
            .rect(tab_length, tab_width)
        )
    
        # Bottom tab
        bottom_tab = (
            cq.Workplane("XY")
            .center(0, tab_y_bottom)
            .rect(tab_length, tab_width)
        )
    
        # Extrude each and union them
        main_solid = main_rect.extrude(height)
        top_solid = top_tab.extrude(height)
        bottom_solid = bottom_tab.extrude(height)
    
        # Union all parts
        combined = main_solid.union(top_solid).union(bottom_solid)
    
        # Cut circular hole through center
        result = (
            combined
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997071/gpt_generated.stl')
