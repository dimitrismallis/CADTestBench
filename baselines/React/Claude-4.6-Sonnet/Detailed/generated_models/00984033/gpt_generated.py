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
        length = 1.5
        width = 0.017559
        height = 0.546823
    
        hole_diameter = 0.301003
        hole_radius = hole_diameter / 2
    
        # Hole spacing
        hole_spacing = hole_diameter + 0.050167  # 0.351170
    
        # Hole positions relative to plate center
        # Plate centered at origin: X from -0.75 to 0.75, Z from -0.273412 to 0.273412
        left_edge = -length / 2
        top_edge = height / 2
    
        # First hole center
        x1 = left_edge + 0.446488
        z1 = top_edge - 0.050167
    
        # Second and third hole centers
        x2 = x1 + hole_spacing
        x3 = x2 + hole_spacing
    
        # Create the rectangular plate (box centered at origin)
        plate = cq.Workplane("XY").box(length, width, height)
    
        # Cut holes through the Y direction (width direction)
        # Use the XZ face (front face, normal in Y direction) to place holes
        # We need to cut cylinders along Y axis
    
        hole_centers = [(x1, z1), (x2, z1), (x3, z1)]
    
        for (hx, hz) in hole_centers:
            # Create a cylinder along Y axis at position (hx, hz)
            cyl = cq.Workplane("XZ").workplane(offset=-width/2 - 0.01).center(hx, hz).circle(hole_radius).extrude(width + 0.02)
            plate = plate.cut(cyl)
    
        # Rotate 180 degrees around Z-axis
        plate = plate.rotate((0, 0, 0), (0, 0, 1), 180)
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00984033/gpt_generated.stl')
