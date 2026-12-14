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
        hex_radius = 20       # circumradius of hexagon (vertex to center)
        hex_height = 10       # height of hexagon extrusion
        square_size = 18      # side length of the square
        square_height = 12    # height of square extrusion
        square_rotation = 15  # degrees rotation to avoid parallel edges with hexagon
    
        # Step 1: Create the hexagon base
        # A regular hexagon with 6 sides, inscribed in a circle of hex_radius
        hex_points = []
        for i in range(6):
            angle = math.radians(30 + i * 60)  # start at 30° so flat sides are horizontal
            x = hex_radius * math.cos(angle)
            y = hex_radius * math.sin(angle)
            hex_points.append((x, y))
    
        # Build hexagon using polygon
        hex_base = (
            cq.Workplane("XY")
            .polygon(6, hex_radius * 2)  # polygon takes nSides and diameter (2*circumradius)
            .extrude(hex_height)
        )
    
        # Step 2: Create the square on top of the hexagon
        # The square is centered at the same point, rotated by 15 degrees
        square_top = (
            cq.Workplane("XY")
            .workplane(offset=hex_height)  # move to top of hexagon
            .transformed(rotate=cq.Vector(0, 0, square_rotation))  # rotate in XY plane
            .rect(square_size, square_size)
            .extrude(square_height)
        )
    
        # Combine the two parts
        result = hex_base.union(square_top)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997785/gpt_generated.stl')
