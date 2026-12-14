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
        # Define the parallelogram points
        points = [
            (0.6147, 0),
            (1.500795, 0),
            (0.886095, 0.354438),
            (0, 0.354438)
        ]
    
        # Create the parallelogram base
        parallelogram = (
            cq.Workplane("XY")
            .moveTo(points[0][0], points[0][1])
            .lineTo(points[1][0], points[1][1])
            .lineTo(points[2][0], points[2][1])
            .lineTo(points[3][0], points[3][1])
            .close()
        )
    
        # Extrude the parallelogram to the specified height
        extruded_parallelogram = parallelogram.extrude(0.425326)
    
        # Calculate the center of the parallelogram
        # For a parallelogram, the center is the average of all vertices
        center_x = sum(p[0] for p in points) / 4
        center_y = sum(p[1] for p in points) / 4
    
        # Create a square with the specified dimensions
        square_size_x = 0.306589
        square_size_y = 0.25874
    
        # Create the square centered at the parallelogram center
        # We need to work on the top face to create the cut
        result = (
            extruded_parallelogram
            .faces(">Z")  # Select the top face
            .workplane()  # Create a workplane on the top face
            .center(center_x, center_y)  # Move to the center of the parallelogram
            .rect(square_size_x, square_size_y)  # Create the square
            .cutThruAll()  # Cut through the entire height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00039365/gpt_generated.stl')
