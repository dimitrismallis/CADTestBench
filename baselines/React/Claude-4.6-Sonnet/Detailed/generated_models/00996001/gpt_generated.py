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
        # Dimensions
        col_width = 0.416667    # width of each upright column
        horiz_thickness = 0.083333  # thickness of horizontal section
        extrude_height = 0.475  # extrusion height
        hole_diameter = 0.1375  # hole diameter
    
        # Total width of the U-shape
        total_width = 1.0
        # Inner gap between columns
        inner_gap = total_width - 2 * col_width  # = 0.166666
    
        # Height of the columns (legs of U)
        col_height = col_width  # = 0.416667
    
        # Total height of U profile
        total_height = col_height + horiz_thickness  # = 0.5
    
        # Build the U-shaped profile using line segments
        # Starting from bottom-left corner, going clockwise
        # The U opens upward (like a U), so horizontal bar is at bottom
        # For upside-down table: columns point up, horizontal bar at bottom
    
        # Profile points (U-shape, open at top):
        # Bottom-left -> bottom-right (horizontal bar bottom)
        # -> up right column -> across top right
        # -> down inner right -> across inner bottom
        # -> up inner left -> across top left
        # -> down left column -> back to start
    
        # Let's define the U profile centered at origin
        hw = total_width / 2   # half width = 0.5
    
        # U-shape profile (open at top):
        # Outer boundary goes: 
        #   (-hw, 0) -> (hw, 0) -> (hw, total_height) -> (hw - col_width, total_height)
        #   -> (hw - col_width, horiz_thickness) -> (-(hw - col_width), horiz_thickness)
        #   -> (-(hw - col_width), total_height) -> (-hw, total_height) -> (-hw, 0)
    
        result = (
            cq.Workplane("XY")
            .moveTo(-hw, 0)
            .lineTo(hw, 0)
            .lineTo(hw, total_height)
            .lineTo(hw - col_width, total_height)
            .lineTo(hw - col_width, horiz_thickness)
            .lineTo(-(hw - col_width), horiz_thickness)
            .lineTo(-(hw - col_width), total_height)
            .lineTo(-hw, total_height)
            .close()
            .extrude(extrude_height)
        )
    
        # The horizontal surface of the table is the bottom face (at z=0 after extrusion)
        # Actually, for an upside-down table, the horizontal bar is the "table top" 
        # which is now at the bottom. The hole goes through the horizontal section.
    
        # Find the horizontal bar face - it's the top face of the horizontal bar
        # which is at y = horiz_thickness (inner bottom of U)
        # But after extrusion in Z, the faces are:
        # - Bottom face at Z=0
        # - Top face at Z=extrude_height
        # - Various side faces
    
        # The center of the horizontal section (bar) is at:
        # x = 0, y = horiz_thickness/2, z = extrude_height/2
        # The inner top surface of the horizontal bar is at y = horiz_thickness
    
        # For the hole at center of horizontal surface:
        # The horizontal bar's top surface (inner face) is at y = horiz_thickness
        # Center of this face: x=0, z=extrude_height/2
    
        # Let's add the hole through the horizontal bar
        # The hole should go through the horizontal section (thickness = horiz_thickness)
        # Center of horizontal bar top face: (0, horiz_thickness, extrude_height/2)
    
        # Select the inner horizontal face (facing +Y at y=horiz_thickness)
        # and drill a hole
        result = (
            result
            .faces(">Y[-2]")  # Try to get the inner horizontal face
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00996001/gpt_generated.stl')
