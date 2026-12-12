# Storage Directory

This directory contains local data storage for Universal 3D Studio.

## Structure

```
storage/
├── uploads/    # User uploaded files (input models, images, etc.)
├── cache/      # Temporary processing data and intermediate files
└── outputs/    # Generated 3D models and exports
```

## Important Notes

- **All content** in these directories (except `.gitkeep` files) is **gitignored**
- Files are **local to your machine** and not committed to the repository
- Backend automatically creates these directories on startup if missing
- Safe to delete cache contents at any time
- Outputs can be backed up or moved as needed

## Cleanup

To clean up storage:

```bash
# Clear cache only (safe)
rm -rf storage/cache/*

# Clear everything (WARNING: loses all data)
rm -rf storage/uploads/* storage/cache/* storage/outputs/*
```

On Windows:
```powershell
# Clear cache only
Remove-Item storage/cache/* -Recurse -Force

# Clear everything
Remove-Item storage/uploads/* -Recurse -Force
Remove-Item storage/cache/* -Recurse -Force
Remove-Item storage/outputs/* -Recurse -Force
```

## Size Management

Monitor storage size:
```bash
# Linux/Mac
du -sh storage/*

# Windows
Get-ChildItem storage -Recurse | Measure-Object -Property Length -Sum
```
