"""Mock 3D engine for testing with realistic GLB generation"""

import asyncio
import time
import struct
import json
import base64
from pathlib import Path
from typing import Optional, Callable
import numpy as np

from app.engines.base import BaseEngine, EngineCapabilities
from app.models.job import JobParameters, JobResult
from app.config import settings


class MockEngine(BaseEngine):
    """
    Mock engine that generates realistic test 3D models
    
    When MOCK_3D_ENGINE=true or when real models aren't available,
    this engine creates valid GLB files with proper geometry.
    """
    
    @property
    def name(self) -> str:
        return "mock"
    
    @property
    def display_name(self) -> str:
        return "Mock Engine (Testing)"
    
    @property
    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supported_formats=["glb", "obj", "stl", "ply"],
            max_resolution=2048,
            supports_texture=True,
            supports_prompt=True,
            supports_image_input=True,
            gpu_required=False,
        )
    
    def _generate_cube_mesh(self) -> dict:
        """Generate a simple cube mesh"""
        # Cube vertices (8 corners)
        vertices = np.array([
            [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],  # Back face
            [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]       # Front face
        ], dtype=np.float32)
        
        # Cube faces (12 triangles, 2 per face)
        faces = np.array([
            [0, 1, 2], [0, 2, 3],  # Back
            [4, 6, 5], [4, 7, 6],  # Front
            [0, 4, 5], [0, 5, 1],  # Bottom
            [2, 6, 7], [2, 7, 3],  # Top
            [0, 3, 7], [0, 7, 4],  # Left
            [1, 5, 6], [1, 6, 2]   # Right
        ], dtype=np.uint16)
        
        # Normals (per vertex, simplified)
        normals = np.array([
            [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
            [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]
        ], dtype=np.float32)
        # Normalize
        normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
        
        # UV coordinates
        uvs = np.array([
            [0, 0], [1, 0], [1, 1], [0, 1],
            [0, 0], [1, 0], [1, 1], [0, 1]
        ], dtype=np.float32)
        
        return {
            "vertices": vertices,
            "faces": faces,
            "normals": normals,
            "uvs": uvs
        }
    
    def _create_glb_file(self, mesh_data: dict, output_path: Path, with_texture: bool = True):
        """
        Create a valid GLB file from mesh data
        
        GLB format:
        - 12-byte header
        - JSON chunk (scene description)
        - Binary chunk (geometry data)
        """
        vertices = mesh_data["vertices"]
        faces = mesh_data["faces"]
        normals = mesh_data["normals"]
        uvs = mesh_data["uvs"]
        
        # Flatten arrays
        vertex_data = vertices.flatten().tobytes()
        normal_data = normals.flatten().tobytes()
        uv_data = uvs.flatten().tobytes()
        indices_data = faces.flatten().tobytes()
        
        # Calculate buffer offsets
        vertex_offset = 0
        vertex_length = len(vertex_data)
        
        normal_offset = vertex_length
        normal_length = len(normal_data)
        
        uv_offset = normal_offset + normal_length
        uv_length = len(uv_data)
        
        indices_offset = uv_offset + uv_length
        indices_length = len(indices_data)
        
        total_buffer_length = vertex_length + normal_length + uv_length + indices_length
        
        # Create glTF JSON
        gltf = {
            "asset": {"version": "2.0", "generator": "MockEngine"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0}],
            "meshes": [{
                "primitives": [{
                    "attributes": {
                        "POSITION": 0,
                        "NORMAL": 1,
                        "TEXCOORD_0": 2
                    },
                    "indices": 3,
                    "mode": 4  # TRIANGLES
                }]
            }],
            "accessors": [
                {  # 0: POSITION
                    "bufferView": 0,
                    "componentType": 5126,  # FLOAT
                    "count": len(vertices),
                    "type": "VEC3",
                    "min": vertices.min(axis=0).tolist(),
                    "max": vertices.max(axis=0).tolist()
                },
                {  # 1: NORMAL
                    "bufferView": 1,
                    "componentType": 5126,  # FLOAT
                    "count": len(normals),
                    "type": "VEC3"
                },
                {  # 2: TEXCOORD_0
                    "bufferView": 2,
                    "componentType": 5126,  # FLOAT
                    "count": len(uvs),
                    "type": "VEC2"
                },
                {  # 3: INDICES
                    "bufferView": 3,
                    "componentType": 5123,  # UNSIGNED_SHORT
                    "count": len(faces.flatten()),
                    "type": "SCALAR"
                }
            ],
            "bufferViews": [
                {"buffer": 0, "byteOffset": vertex_offset, "byteLength": vertex_length, "target": 34962},
                {"buffer": 0, "byteOffset": normal_offset, "byteLength": normal_length, "target": 34962},
                {"buffer": 0, "byteOffset": uv_offset, "byteLength": uv_length, "target": 34962},
                {"buffer": 0, "byteOffset": indices_offset, "byteLength": indices_length, "target": 34963}
            ],
            "buffers": [{"byteLength": total_buffer_length}]
        }
        
        # Convert JSON to bytes
        json_data = json.dumps(gltf, separators=(',', ':')).encode('utf-8')
        json_padding = (4 - len(json_data) % 4) % 4
        json_data += b' ' * json_padding
        json_length = len(json_data)
        
        # Combine binary data
        bin_data = vertex_data + normal_data + uv_data + indices_data
        bin_padding = (4 - len(bin_data) % 4) % 4
        bin_data += b'\x00' * bin_padding
        bin_length = len(bin_data)
        
        # GLB header
        magic = 0x46546C67  # "glTF"
        version = 2
        total_length = 12 + 8 + json_length + 8 + bin_length
        
        # Write GLB file
        with open(output_path, 'wb') as f:
            # Header
            f.write(struct.pack('<III', magic, version, total_length))
            
            # JSON chunk
            f.write(struct.pack('<II', json_length, 0x4E4F534A))  # "JSON"
            f.write(json_data)
            
            # Binary chunk
            f.write(struct.pack('<II', bin_length, 0x004E4942))  # "BIN\0"
            f.write(bin_data)
    
    def _create_obj_file(self, mesh_data: dict, output_path: Path):
        """Create a simple OBJ file"""
        vertices = mesh_data["vertices"]
        faces = mesh_data["faces"]
        normals = mesh_data["normals"]
        uvs = mesh_data["uvs"]
        
        with open(output_path, 'w') as f:
            f.write("# Generated by MockEngine\n")
            f.write(f"# Vertices: {len(vertices)}\n")
            f.write(f"# Faces: {len(faces)}\n\n")
            
            # Write vertices
            for v in vertices:
                f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
            
            f.write("\n")
            
            # Write texture coordinates
            for uv in uvs:
                f.write(f"vt {uv[0]:.6f} {uv[1]:.6f}\n")
            
            f.write("\n")
            
            # Write normals
            for n in normals:
                f.write(f"vn {n[0]:.6f} {n[1]:.6f} {n[2]:.6f}\n")
            
            f.write("\n")
            
            # Write faces (OBJ indices are 1-based)
            for face in faces:
                f.write(f"f {face[0]+1} {face[1]+1} {face[2]+1}\n")
    
    async def generate(
        self,
        params: JobParameters,
        progress_callback: Optional[Callable[[float, str, Optional[str]], None]] = None
    ) -> JobResult:
        """Generate a mock 3D model with stage tracking and realistic GLB output"""
        
        self.validate_parameters(params)
        
        start_time = time.time()
        
        # Helper function for progress reporting with stage
        def report_progress(progress: float, message: str, stage: str):
            if progress_callback:
                # Try new signature with stage parameter
                try:
                    progress_callback(progress, message, stage)
                except TypeError:
                    # Fallback to old signature if stage parameter not supported
                    progress_callback(progress, message)
        
        # Stage 1: Preprocessing (0-20%)
        report_progress(0.0, "Preprocessing input...", "preprocessing")
        await asyncio.sleep(0.5)
        report_progress(0.1, "Analyzing image...", "preprocessing")
        await asyncio.sleep(0.3)
        report_progress(0.2, "Preprocessing complete", "preprocessing")
        
        # Stage 2: Generating mesh (20-60%)
        report_progress(0.2, "Generating 3D mesh...", "generating_mesh")
        await asyncio.sleep(0.6)
        report_progress(0.35, "Building geometry...", "generating_mesh")
        await asyncio.sleep(0.5)
        
        # Generate cube mesh
        mesh_data = self._generate_cube_mesh()
        
        report_progress(0.5, "Optimizing topology...", "generating_mesh")
        await asyncio.sleep(0.4)
        report_progress(0.6, "Mesh generation complete", "generating_mesh")
        
        # Stage 3: Texturing (60-85%) - only if with_texture
        if params.with_texture:
            report_progress(0.6, "Generating textures...", "texturing")
            await asyncio.sleep(0.5)
            report_progress(0.7, "Creating UV maps...", "texturing")
            await asyncio.sleep(0.3)
            report_progress(0.8, "Applying materials...", "texturing")
            await asyncio.sleep(0.3)
            report_progress(0.85, "Texturing complete", "texturing")
        else:
            report_progress(0.85, "Skipping textures", "texturing")
            await asyncio.sleep(0.2)
        
        # Stage 4: Exporting (85-100%)
        report_progress(0.85, f"Exporting to {params.output_format}...", "exporting")
        await asyncio.sleep(0.3)
        
        # Create output file
        output_dir = settings.storage_outputs
        timestamp = int(time.time())
        output_file = output_dir / f"mock_model_{timestamp}.{params.output_format}"
        
        # Generate realistic 3D file based on format
        if params.output_format in ["glb", "stl", "obj"]:
            # Import postprocessing
            from app.postprocessing.mesh_processor import mesh_processor
            from app.postprocessing.mesh_exporter import mesh_exporter
            
            # Create trimesh mesh from our data
            import trimesh as tm
            
            trimesh_mesh = tm.Trimesh(
                vertices=mesh_data['vertices'],
                faces=mesh_data['faces'],
                process=False
            )
            
            # Apply basic processing
            report_progress(0.88, "Processing mesh...", "exporting")
            trimesh_mesh = mesh_processor.clean_mesh(trimesh_mesh)
            trimesh_mesh = mesh_processor.fix_normals(trimesh_mesh)
            
            # Optionally make watertight for 3D printing formats
            if params.output_format in ["stl", "3mf"]:
                report_progress(0.92, "Making watertight for 3D printing...", "exporting")
                trimesh_mesh, _ = mesh_processor.make_watertight(trimesh_mesh)
            
            # Export using exporter
            report_progress(0.95, f"Writing {params.output_format.upper()} file...", "exporting")
            mesh_exporter.export_to_format(
                trimesh_mesh,
                str(output_file),
                params.output_format
            )
        else:
            # For other formats, create a simple text file
            self._create_obj_file(mesh_data, output_file)
        
        report_progress(0.95, "Finalizing export...", "exporting")
        await asyncio.sleep(0.2)
        report_progress(1.0, "Export complete", "exporting")
        
        generation_time = time.time() - start_time
        
        return JobResult(
            output_file=str(output_file),
            format=params.output_format,
            file_size=output_file.stat().st_size,
            generation_time=generation_time,
            metadata={
                "engine": self.name,
                "prompt": params.prompt,
                "quality": params.quality,
                "is_mock": True,
                "note": "This is a test model generated by MockEngine. Use real engines (trellis, hunyuan3d) for production.",
                "vertices": len(mesh_data["vertices"]),
                "faces": len(mesh_data["faces"]),
            }
        )
