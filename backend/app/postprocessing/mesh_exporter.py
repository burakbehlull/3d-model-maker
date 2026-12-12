"""Mesh export to multiple formats"""

import trimesh
from pathlib import Path
from typing import Optional, Dict, Any
from loguru import logger


class MeshExporter:
    """
    Export meshes to various formats
    
    Supported formats:
    - GLB: glTF binary (default, best for web/AR)
    - STL: Stereolithography (3D printing)
    - OBJ: Wavefront OBJ (universal)
    - PLY: Polygon File Format
    - 3MF: 3D Manufacturing Format (3D printing)
    """
    
    SUPPORTED_FORMATS = ["glb", "gltf", "stl", "obj", "ply", "3mf"]
    
    @staticmethod
    def export_glb(
        mesh: trimesh.Trimesh,
        output_path: str,
        include_normals: bool = True,
        include_colors: bool = True
    ) -> Path:
        """
        Export mesh to GLB format
        
        Args:
            mesh: Input mesh
            output_path: Output file path
            include_normals: Include vertex normals
            include_colors: Include vertex colors if available
            
        Returns:
            Path to exported file
        """
        logger.info(f"Exporting to GLB: {output_path}")
        
        output_path = Path(output_path)
        
        try:
            # Export to GLB
            mesh.export(
                str(output_path),
                file_type='glb',
                include_normals=include_normals
            )
            
            file_size = output_path.stat().st_size
            logger.info(f"GLB exported successfully: {file_size / 1024:.1f} KB")
            
            return output_path
            
        except Exception as e:
            logger.error(f"GLB export failed: {e}")
            raise
    
    @staticmethod
    def export_stl(
        mesh: trimesh.Trimesh,
        output_path: str,
        binary: bool = True
    ) -> Path:
        """
        Export mesh to STL format
        
        Args:
            mesh: Input mesh
            output_path: Output file path
            binary: Use binary STL (smaller file size)
            
        Returns:
            Path to exported file
        """
        logger.info(f"Exporting to STL (binary={binary}): {output_path}")
        
        output_path = Path(output_path)
        
        try:
            # Ensure output has .stl extension
            if output_path.suffix.lower() != '.stl':
                output_path = output_path.with_suffix('.stl')
            
            # Export to STL
            with open(output_path, 'wb' if binary else 'w') as f:
                mesh.export(f, file_type='stl')
            
            file_size = output_path.stat().st_size
            logger.info(f"STL exported successfully: {file_size / 1024:.1f} KB")
            
            return output_path
            
        except Exception as e:
            logger.error(f"STL export failed: {e}")
            raise
    
    @staticmethod
    def export_obj(
        mesh: trimesh.Trimesh,
        output_path: str,
        include_normals: bool = True,
        include_texture: bool = True
    ) -> Path:
        """
        Export mesh to OBJ format
        
        Args:
            mesh: Input mesh
            output_path: Output file path
            include_normals: Include vertex normals
            include_texture: Include texture coordinates if available
            
        Returns:
            Path to exported file
        """
        logger.info(f"Exporting to OBJ: {output_path}")
        
        output_path = Path(output_path)
        
        try:
            # Ensure output has .obj extension
            if output_path.suffix.lower() != '.obj':
                output_path = output_path.with_suffix('.obj')
            
            # Export to OBJ
            with open(output_path, 'w') as f:
                mesh.export(
                    f,
                    file_type='obj',
                    include_normals=include_normals
                )
            
            file_size = output_path.stat().st_size
            logger.info(f"OBJ exported successfully: {file_size / 1024:.1f} KB")
            
            return output_path
            
        except Exception as e:
            logger.error(f"OBJ export failed: {e}")
            raise
    
    @staticmethod
    def export_ply(
        mesh: trimesh.Trimesh,
        output_path: str,
        binary: bool = True,
        include_colors: bool = True
    ) -> Path:
        """
        Export mesh to PLY format
        
        Args:
            mesh: Input mesh
            output_path: Output file path
            binary: Use binary PLY (smaller file size)
            include_colors: Include vertex colors if available
            
        Returns:
            Path to exported file
        """
        logger.info(f"Exporting to PLY (binary={binary}): {output_path}")
        
        output_path = Path(output_path)
        
        try:
            # Ensure output has .ply extension
            if output_path.suffix.lower() != '.ply':
                output_path = output_path.with_suffix('.ply')
            
            # Export to PLY
            with open(output_path, 'wb' if binary else 'w') as f:
                mesh.export(
                    f,
                    file_type='ply',
                    encoding='binary' if binary else 'ascii'
                )
            
            file_size = output_path.stat().st_size
            logger.info(f"PLY exported successfully: {file_size / 1024:.1f} KB")
            
            return output_path
            
        except Exception as e:
            logger.error(f"PLY export failed: {e}")
            raise
    
    @staticmethod
    def export_3mf(
        mesh: trimesh.Trimesh,
        output_path: str
    ) -> Path:
        """
        Export mesh to 3MF format (3D Manufacturing Format)
        
        Args:
            mesh: Input mesh
            output_path: Output file path
            
        Returns:
            Path to exported file
            
        Raises:
            ValueError: If 3MF export is not supported
        """
        logger.info(f"Exporting to 3MF: {output_path}")
        
        output_path = Path(output_path)
        
        try:
            # Check if trimesh supports 3MF export
            # 3MF support in trimesh is limited, may need external library
            
            # Ensure output has .3mf extension
            if output_path.suffix.lower() != '.3mf':
                output_path = output_path.with_suffix('.3mf')
            
            # Try direct export
            try:
                mesh.export(str(output_path), file_type='3mf')
                file_size = output_path.stat().st_size
                logger.info(f"3MF exported successfully: {file_size / 1024:.1f} KB")
                return output_path
            except (ValueError, KeyError):
                # 3MF not directly supported, try workaround
                logger.warning("Direct 3MF export not supported, converting via STL")
                
                # Export to STL first, then convert
                temp_stl = output_path.with_suffix('.stl')
                MeshExporter.export_stl(mesh, str(temp_stl), binary=True)
                
                # Try to convert STL to 3MF if library available
                try:
                    from py3mf import Lib3MF
                    
                    # Load STL and convert to 3MF
                    wrapper = Lib3MF.Wrapper()
                    model = wrapper.CreateModel()
                    reader = model.QueryReader("stl")
                    reader.ReadFromFile(str(temp_stl))
                    
                    writer = model.QueryWriter("3mf")
                    writer.WriteToFile(str(output_path))
                    
                    # Clean up temp file
                    temp_stl.unlink()
                    
                    file_size = output_path.stat().st_size
                    logger.info(f"3MF exported via conversion: {file_size / 1024:.1f} KB")
                    return output_path
                    
                except ImportError:
                    # py3mf not available, return STL with warning
                    logger.error("3MF export requires py3mf library. Returning STL instead.")
                    temp_stl.rename(output_path.with_suffix('.stl'))
                    raise ValueError(
                        "3MF format not supported. Install py3mf library for 3MF export. "
                        "Alternatively, use STL format for 3D printing."
                    )
            
        except Exception as e:
            logger.error(f"3MF export failed: {e}")
            raise
    
    @staticmethod
    def export_to_format(
        mesh: trimesh.Trimesh,
        output_path: str,
        format: str,
        **kwargs
    ) -> Path:
        """
        Export mesh to specified format
        
        Args:
            mesh: Input mesh
            output_path: Output file path
            format: Output format (glb, stl, obj, ply, 3mf)
            **kwargs: Format-specific options
            
        Returns:
            Path to exported file
            
        Raises:
            ValueError: If format is not supported
        """
        format = format.lower()
        
        if format not in MeshExporter.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported format: {format}. "
                f"Supported: {', '.join(MeshExporter.SUPPORTED_FORMATS)}"
            )
        
        # Route to appropriate exporter
        if format == 'glb' or format == 'gltf':
            return MeshExporter.export_glb(mesh, output_path, **kwargs)
        elif format == 'stl':
            return MeshExporter.export_stl(mesh, output_path, **kwargs)
        elif format == 'obj':
            return MeshExporter.export_obj(mesh, output_path, **kwargs)
        elif format == 'ply':
            return MeshExporter.export_ply(mesh, output_path, **kwargs)
        elif format == '3mf':
            return MeshExporter.export_3mf(mesh, output_path)
        else:
            raise ValueError(f"Format {format} not implemented")
    
    @staticmethod
    def convert_format(
        input_path: str,
        output_path: str,
        output_format: Optional[str] = None,
        process: bool = True,
        **kwargs
    ) -> Path:
        """
        Convert mesh from one format to another
        
        Args:
            input_path: Input mesh file path
            output_path: Output file path
            output_format: Output format (inferred from output_path if not specified)
            process: Apply basic mesh processing before export
            **kwargs: Format-specific options
            
        Returns:
            Path to exported file
        """
        from app.postprocessing.mesh_processor import mesh_processor
        
        logger.info(f"Converting mesh: {input_path} -> {output_path}")
        
        # Load mesh
        mesh = trimesh.load(input_path, force='mesh')
        
        # Apply basic processing if requested
        if process:
            mesh = mesh_processor.clean_mesh(mesh)
            mesh = mesh_processor.fix_normals(mesh)
        
        # Infer output format from path if not specified
        if output_format is None:
            output_format = Path(output_path).suffix[1:].lower()  # Remove leading dot
        
        # Export
        return MeshExporter.export_to_format(
            mesh,
            output_path,
            output_format,
            **kwargs
        )


# Singleton instance
mesh_exporter = MeshExporter()
