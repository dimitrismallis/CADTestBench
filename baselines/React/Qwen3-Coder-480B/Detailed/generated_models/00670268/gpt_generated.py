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
        # Define parameters
        # Large cylinder
        large_height = 0.75
        large_diameter = 0.470339
        large_radius = large_diameter / 2
    
        # Small cylinder (1/8 height, 1/4 diameter of large)
        small_height = 0.082627
        small_diameter = 0.152542
        small_radius = small_diameter / 2
    
        # Third cylinder (2x height, 1/2 diameter of small)
        third_height = 0.190678
        third_diameter = 0.075981
        third_radius = third_diameter / 2
    
        # Padding from edge of large cylinder
        padding = 0.247881
    
        # Calculate position for the smaller cylinders
        # Distance from center of large cylinder base to center of small cylinder
        radial_distance = large_radius - padding
    
        # Create the large cylinder
        large_cylinder = cq.Workplane("XY").circle(large_radius).extrude(large_height)
    
        # Add the smaller cylinder protruding from the bottom base (-Z direction)
        # Position it radially from center of the bottom face
        small_cylinder = (
            large_cylinder
            .faces("<Z")  # Select bottom face
            .workplane()
            .center(radial_distance, 0)  # Move radially from center
            .circle(small_radius)
            .extrude(-small_height)  # Extrude downward (negative Z)
        )
    
        # Add the third cylinder concentric with the second but protruding outward
        # We need to work from the same bottom face of the large cylinder
        # Since we've already added the small cylinder, we need to reference the original face
        final_model = (
            small_cylinder
            .faces("<Z")  # Select the bottom face of the large cylinder (still available)
            .workplane()
            .center(radial_distance, 0)  # Same radial position as second cylinder
            .circle(third_radius)
            .extrude(third_height)  # Extrude upward from the base (positive Z)
        )
    
        # Rotate the entire assembly -90 degrees around Y-axis
        rotated_model = final_model.rotate((0, 0, 0), (0, 1, 0), -90)
    
        return rotated_model
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670268/gpt_generated.stl')
