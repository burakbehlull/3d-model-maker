"""Mesh processing and optimization utilities"""

import trimesh
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any
from loguru import logger


class MeshProcessor:
    """
    Post-process and optimize 3D meshes
    
    Features:
    - Mesh cleaning and repair
    - Normal fixing
    - Watertight mesh generation
    - Decimation and simplification
    - 3D print optimization
    """
    
    _pymeshlab_available: Optional[bool] = None
    
    @classmethod
    def _check_pymeshlab(cls) -> bool:
        """Check if PyMeshLab is available"""
        if cls._pymeshlab_available is None:
            try:
                import pymeshlab
                cls._pymeshlab_available = True
                logger.info("PyMeshLab available for advanced mesh processing")
            except ImportError:
                cls._pymeshlab_available = False
                logger.info("PyMeshLab not available, using trimesh-only processing")
        
        return cls._pymeshlab_available
    
    @staticmethod
    def load_mesh(file_path: str) -> trimesh.Trimesh:
        """
        Load mesh from file
        
        Args:
            file_path: Path to mesh file
            
        Returns:
            Loaded mesh
        """
        try:
            mesh = trimesh.load(file_path, force='mesh')
            logger.info(f"Loaded mesh: {mesh.vertices.shape[0]} vertices, {mesh.faces.shape[0]} faces")
            return mesh
        except Exception as e:
            logger.error(f"Failed to load mesh from {file_path}: {e}")
            raise
    
    @staticmethod
    def clean_mesh(mesh: trimesh.Trimesh, aggressive: bool = False) -> trimesh.Trimesh:
        """
        Clean mesh by removing degenerate and duplicate elements
        
        Args:
            mesh: Input mesh
            aggressive: Use aggressive cleaning (may alter geometry more)
            
        Returns:
            Cleaned mesh
        """
        logger.info("Cleaning mesh...")
        
        original_vertices = len(mesh.vertices)
        original_faces = len(mesh.faces)
        
        # Remove duplicate vertices
        mesh.merge_vertices()
        
        # Remove degenerate and duplicate faces manually
        # Trimesh doesn't have remove_degenerate_faces() or remove_duplicate_faces()
        # We need to filter them manually
        
        valid_faces = []
        seen_faces = set()
        
        for face in mesh.faces:
            # Skip degenerate faces (faces with duplicate vertices)
            if len(set(face)) != 3:
                continue
            
            # Skip duplicate faces (same vertices in any order)
            sorted_face = tuple(sorted(face))
            if sorted_face in seen_faces:
                continue
            
            seen_faces.add(sorted_face)
            valid_faces.append(face)
        
        if len(valid_faces) < len(mesh.faces):
            faces_removed = len(mesh.faces) - len(valid_faces)
            mesh = trimesh.Trimesh(
                vertices=mesh.vertices,
                faces=np.array(valid_faces),
                process=False
            )
            logger.debug(f"Removed {faces_removed} degenerate/duplicate faces")
        
        # Remove unreferenced vertices
        mesh.remove_unreferenced_vertices()
        
        if aggressive:
            # Remove small isolated components
            components = mesh.split(only_watertight=False)
            if len(components) > 1:
                # Keep only the largest component
                largest = max(components, key=lambda m: len(m.vertices))
                mesh = largest
                logger.info(f"Removed {len(components) - 1} small components")
        
        vertices_removed = original_vertices - len(mesh.vertices)
        faces_removed = original_faces - len(mesh.faces)
        
        logger.info(f"Cleaned mesh: removed {vertices_removed} vertices, {faces_removed} faces")
        logger.info(f"Result: {len(mesh.vertices)} vertices, {len(mesh.faces)} faces")
        
        return mesh
    
    @staticmethod
    def fix_normals(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """
        Fix mesh normals for consistent orientation
        
        Args:
            mesh: Input mesh
            
        Returns:
            Mesh with fixed normals
        """
        logger.info("Fixing normals...")
        
        # Fix winding order (make all faces have consistent orientation)
        trimesh.repair.fix_winding(mesh)
        
        # Fix face normals
        trimesh.repair.fix_normals(mesh)
        
        # Recompute vertex normals
        mesh.vertex_normals
        
        logger.info("Normals fixed")
        
        return mesh
    
    @staticmethod
    def make_watertight(
        mesh: trimesh.Trimesh,
        method: str = "auto"
    ) -> tuple[trimesh.Trimesh, bool]:
        """
        Attempt to make mesh watertight (closed, manifold)
        
        Args:
            mesh: Input mesh
            method: "auto", "fill_holes", "convex_hull"
            
        Returns:
            Tuple of (processed mesh, success flag)
        """
        logger.info(f"Making mesh watertight (method: {method})...")
        
        # Check if already watertight
        if mesh.is_watertight:
            logger.info("Mesh is already watertight")
            return mesh, True
        
        original_mesh = mesh.copy()
        
        try:
            if method == "convex_hull":
                # Simple convex hull (most aggressive)
                mesh = mesh.convex_hull
                logger.info("Created convex hull")
                
            elif method == "fill_holes":
                # Fill holes
                trimesh.repair.fill_holes(mesh)
                logger.info("Filled holes")
                
            else:  # auto
                # Try to fill holes first
                trimesh.repair.fill_holes(mesh)
                
                # If still not watertight, try convex hull
                if not mesh.is_watertight:
                    logger.warning("Hole filling failed, using convex hull")
                    mesh = mesh.convex_hull
            
            # Verify result
            if mesh.is_watertight:
                logger.info("Successfully made mesh watertight")
                return mesh, True
            else:
                logger.warning("Failed to make mesh watertight, returning original")
                return original_mesh, False
                
        except Exception as e:
            logger.error(f"Error making mesh watertight: {e}")
            return original_mesh, False
    
    @staticmethod
    def decimate_mesh(
        mesh: trimesh.Trimesh,
        target_faces: Optional[int] = None,
        reduction_factor: Optional[float] = None,
        aggressive: bool = False
    ) -> trimesh.Trimesh:
        """
        Reduce mesh complexity while preserving shape
        
        Args:
            mesh: Input mesh
            target_faces: Target number of faces (alternative to reduction_factor)
            reduction_factor: Reduction factor (0.0-1.0, e.g., 0.5 = reduce by half)
            aggressive: Use more aggressive decimation
            
        Returns:
            Decimated mesh
        """
        original_faces = len(mesh.faces)
        
        if target_faces is None and reduction_factor is None:
            logger.warning("No decimation parameters specified")
            return mesh
        
        if reduction_factor is not None:
            target_faces = int(original_faces * (1.0 - reduction_factor))
        
        logger.info(f"Decimating mesh from {original_faces} to {target_faces} faces...")
        
        try:
            # Use trimesh's simplification
            if aggressive:
                # More aggressive simplification
                mesh = mesh.simplify_quadric_decimation(target_faces)
            else:
                # Standard simplification
                mesh = mesh.simplify_quadric_decimation(target_faces)
            
            logger.info(f"Decimated to {len(mesh.faces)} faces ({len(mesh.faces)/original_faces*100:.1f}%)")
            
        except Exception as e:
            logger.error(f"Decimation failed: {e}")
        
        return mesh
    
    @staticmethod
    def optimize_for_3d_printing(
        mesh: trimesh.Trimesh,
        make_solid: bool = True,
        fix_normals: bool = True,
        remove_small_components: bool = True
    ) -> trimesh.Trimesh:
        """
        Optimize mesh for 3D printing
        
        Args:
            mesh: Input mesh
            make_solid: Try to make mesh watertight
            fix_normals: Fix normal orientation
            remove_small_components: Remove small disconnected parts
            
        Returns:
            Optimized mesh
        """
        logger.info("Optimizing mesh for 3D printing...")
        
        # Clean mesh
        mesh = MeshProcessor.clean_mesh(mesh, aggressive=remove_small_components)
        
        # Fix normals
        if fix_normals:
            mesh = MeshProcessor.fix_normals(mesh)
        
        # Make watertight
        if make_solid:
            mesh, success = MeshProcessor.make_watertight(mesh)
            if not success:
                logger.warning("Could not make mesh watertight - 3D printing may fail")
        
        # Additional 3D printing checks
        is_watertight = mesh.is_watertight
        is_manifold = mesh.is_winding_consistent
        
        logger.info(f"3D print readiness: watertight={is_watertight}, manifold={is_manifold}")
        
        return mesh
    
    @classmethod
    def process_with_pymeshlab(
        cls,
        mesh: trimesh.Trimesh,
        operations: list[str] = None
    ) -> trimesh.Trimesh:
        """
        Process mesh with PyMeshLab (if available)
        
        Args:
            mesh: Input mesh
            operations: List of operations to perform
            
        Returns:
            Processed mesh
        """
        if not cls._check_pymeshlab():
            logger.warning("PyMeshLab not available, skipping advanced processing")
            return mesh
        
        try:
            import pymeshlab
            
            # Create MeshSet
            ms = pymeshlab.MeshSet()
            
            # Convert trimesh to pymeshlab mesh
            m = pymeshlab.Mesh(
                vertex_matrix=mesh.vertices,
                face_matrix=mesh.faces,
                v_normals_matrix=mesh.vertex_normals if hasattr(mesh, 'vertex_normals') else None
            )
            ms.add_mesh(m)
            
            # Apply operations
            if operations is None:
                operations = ['remove_duplicate_vertices', 'remove_duplicate_faces']
            
            for op in operations:
                if op == 'remove_duplicate_vertices':
                    ms.meshing_remove_duplicate_vertices()
                elif op == 'remove_duplicate_faces':
                    ms.meshing_remove_duplicate_faces()
                elif op == 'repair_non_manifold':
                    ms.meshing_repair_non_manifold_edges()
                elif op == 'close_holes':
                    ms.meshing_close_holes(maxholesize=30)
                elif op == 'smooth':
                    ms.apply_coord_laplacian_smoothing()
                else:
                    logger.warning(f"Unknown PyMeshLab operation: {op}")
            
            # Convert back to trimesh
            current_mesh = ms.current_mesh()
            result = trimesh.Trimesh(
                vertices=current_mesh.vertex_matrix(),
                faces=current_mesh.face_matrix(),
                process=False
            )
            
            logger.info("PyMeshLab processing complete")
            return result
            
        except Exception as e:
            logger.error(f"PyMeshLab processing failed: {e}")
            return mesh
    
    @staticmethod
    def get_mesh_info(mesh: trimesh.Trimesh) -> Dict[str, Any]:
        """
        Get comprehensive mesh information
        
        Args:
            mesh: Input mesh
            
        Returns:
            Dictionary with mesh statistics
        """
        return {
            "vertices": len(mesh.vertices),
            "faces": len(mesh.faces),
            "edges": len(mesh.edges),
            "is_watertight": mesh.is_watertight,
            "is_winding_consistent": mesh.is_winding_consistent,
            "volume": float(mesh.volume) if mesh.is_watertight else None,
            "surface_area": float(mesh.area),
            "bounds": {
                "min": mesh.bounds[0].tolist(),
                "max": mesh.bounds[1].tolist(),
                "extents": mesh.extents.tolist()
            },
            "center_mass": mesh.center_mass.tolist() if mesh.is_watertight else None,
            "euler_number": mesh.euler_number,
        }


# Singleton instance
mesh_processor = MeshProcessor()
