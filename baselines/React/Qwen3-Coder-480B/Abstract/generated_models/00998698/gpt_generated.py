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
        desk_length = 1200
        desk_width = 600
        desk_thickness = 20
        corner_cut_size = 50  # Size of triangle cut from each corner
    
        # Create the octagonal surface by defining all vertices
        half_length = desk_length / 2
        half_width = desk_width / 2
    
        # Define octagon vertices (starting from bottom right and going counter-clockwise)
        vertices = [
            (half_length - corner_cut_size, -half_width),  # Bottom right point
            (half_length, -half_width + corner_cut_size),  # Bottom right corner point
            (half_length, half_width - corner_cut_size),   # Top right corner point
            (half_length - corner_cut_size, half_width),   # Top right point
            (-half_length + corner_cut_size, half_width),  # Top left point
            (-half_length, half_width - corner_cut_size),  # Top left corner point
            (-half_length, -half_width + corner_cut_size), # Bottom left corner point
            (-half_length + corner_cut_size, -half_width)  # Bottom left point
        ]
    
        # Create the octagon and extrude to form desk surface
        desk_surface = cq.Workplane("XY").polyline(vertices).close().extrude(desk_thickness)
    
        # Now create the hexagonal legs/columns
        # Hexagon parameters
        hex_radius = 40  # Radius of the hexagon (distance from center to vertex)
    
        # Position of hexagons (at the center of the end segments of the octagon)
        # The end segments are vertical lines at x = half_length - corner_cut_size and x = -(half_length - corner_cut_size)
        # The center y position is 0 (middle of the desk)
        hex_x_position = half_length - corner_cut_size
    
        # Create first hexagon at the right end (placed on top of desk surface)
        column1 = cq.Workplane("XY", origin=(hex_x_position, 0, desk_thickness)).polygon(6, hex_radius*2).extrude(700)
    
        # Create second hexagon at the left end (placed on top of desk surface)
        column2 = cq.Workplane("XY", origin=(-hex_x_position, 0, desk_thickness)).polygon(6, hex_radius*2).extrude(700)
    
        # Combine everything
        final_result = desk_surface.union(column1).union(column2)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998698/gpt_generated.stl')
