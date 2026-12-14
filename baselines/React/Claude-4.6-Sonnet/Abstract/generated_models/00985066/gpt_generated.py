import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        total_width = 80      # total width of the table
        col_width = 15        # width of each vertical column (legs)
        horiz_thick = 10      # thickness of the horizontal top section
        col_height = 40       # height of the columns (legs going down)
        extrude_depth = 60    # depth of the extrusion (table depth)
    
        # Total height = col_height + horiz_thick
        total_height = col_height + horiz_thick
    
        # Draw the ∩ (inverted U / upside-down table) profile in XY plane
        # The shape looks like an arch:
        #   - Two columns on the sides going down
        #   - A horizontal bar connecting them at the top
        # Columns are slightly wider than the horizontal section thickness
    
        # Profile coordinates (closed wire), starting bottom-left corner going clockwise:
        # Left column bottom-left  -> left column bottom-right -> 
        # up to horiz bottom-left  -> across to horiz bottom-right ->
        # down to right column bottom-left -> right column bottom-right ->
        # up right outer -> across top -> down left outer -> close
    
        half_w = total_width / 2.0
    
        # The profile (∩ shape):
        profile = (
            cq.Workplane("XY")
            .moveTo(-half_w, 0)                          # bottom-left of left column
            .lineTo(-half_w + col_width, 0)              # bottom-right of left column
            .lineTo(-half_w + col_width, col_height)     # top-right of left column (inner)
            .lineTo(half_w - col_width, col_height)      # top-left of right column (inner)
            .lineTo(half_w - col_width, 0)               # bottom-left of right column
            .lineTo(half_w, 0)                           # bottom-right of right column
            .lineTo(half_w, total_height)                # top-right outer
            .lineTo(-half_w, total_height)               # top-left outer
            .close()
        )
    
        # Extrude the profile to create the 3D inverted table
        result = profile.extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00985066/gpt_generated.stl')
