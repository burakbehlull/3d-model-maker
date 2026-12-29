// Prevents additional console window on Windows in release
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use serde::{Deserialize, Serialize};
use sysinfo::System;
use tauri::{
    menu::{Menu, MenuItem},
    tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent},
    Manager, State, WindowEvent,
};
use std::sync::Mutex;

#[derive(Debug, Serialize, Deserialize, Clone)]
struct HardwareInfo {
    total_memory: u64,
    available_memory: u64,
    cpu_count: usize,
    gpu_info: Vec<GpuInfo>,
    recommended_profile: String,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
struct GpuInfo {
    name: String,
    vram: u64, // in bytes
}

#[derive(Debug, Serialize, Deserialize)]
struct BackendStatus {
    running: bool,
    url: String,
    healthy: bool,
}

struct AppState {
    backend_process: Mutex<Option<std::process::Child>>,
    backend_url: String,
}

#[tauri::command]
async fn get_hardware_info() -> Result<HardwareInfo, String> {
    let mut sys = System::new_all();
    sys.refresh_all();

    let total_memory = sys.total_memory();
    let available_memory = sys.available_memory();
    let cpu_count = sys.cpus().len();

    // GPU detection - basic implementation
    let gpu_info = detect_gpu_info();
    
    let recommended_profile = determine_profile(&gpu_info, total_memory);

    Ok(HardwareInfo {
        total_memory,
        available_memory,
        cpu_count,
        gpu_info,
        recommended_profile,
    })
}

fn detect_gpu_info() -> Vec<GpuInfo> {
    // This is a simplified implementation
    // In production, you'd use platform-specific APIs or libraries like wgpu
    
    #[cfg(target_os = "windows")]
    {
        // Windows GPU detection would go here
        // Using Windows APIs or DirectX
    }
    
    // Fallback: return generic info
    vec![GpuInfo {
        name: "Generic GPU".to_string(),
        vram: 4 * 1024 * 1024 * 1024, // 4GB default
    }]
}

fn determine_profile(gpu_info: &[GpuInfo], _total_ram: u64) -> String {
    let total_vram: u64 = gpu_info.iter().map(|g| g.vram).sum();
    let vram_gb = total_vram / (1024 * 1024 * 1024);

    if vram_gb < 4 {
        "low_vram".to_string()
    } else if vram_gb < 12 {
        "balanced".to_string()
    } else {
        "high_detail".to_string()
    }
}

#[tauri::command]
async fn start_backend(state: State<'_, AppState>) -> Result<String, String> {
    {
        let mut process_guard = state.backend_process.lock().unwrap();

        if process_guard.is_some() {
            return Ok("Backend already running".to_string());
        }

        // Start Python backend
        let backend_path = std::env::current_dir()
            .map_err(|e| e.to_string())?
            .join("../backend");

        let child = std::process::Command::new("python")
            .args(&["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"])
            .current_dir(&backend_path)
            .spawn()
            .map_err(|e| format!("Failed to start backend: {}", e))?;

        *process_guard = Some(child);
    }

    // Wait a bit for backend to start
    tokio::time::sleep(tokio::time::Duration::from_secs(2)).await;

    Ok("Backend started successfully".to_string())
}

#[tauri::command]
async fn stop_backend(state: State<'_, AppState>) -> Result<String, String> {
    let mut process_guard = state.backend_process.lock().unwrap();
    
    if let Some(mut child) = process_guard.take() {
        child.kill().map_err(|e| e.to_string())?;
        Ok("Backend stopped successfully".to_string())
    } else {
        Ok("Backend was not running".to_string())
    }
}

#[tauri::command]
async fn check_backend_status(state: State<'_, AppState>) -> Result<BackendStatus, String> {
    let running = {
        let process_guard = state.backend_process.lock().unwrap();
        process_guard.is_some()
    };

    let healthy = if running {
        // Try to ping backend
        match reqwest::get(format!("{}/health", state.backend_url)).await {
            Ok(resp) => resp.status().is_success(),
            Err(_) => false,
        }
    } else {
        false
    };

    Ok(BackendStatus {
        running,
        url: state.backend_url.clone(),
        healthy,
    })
}

#[tauri::command]
async fn open_output_folder() -> Result<String, String> {
    // Get user's documents folder
    let output_path = dirs::document_dir()
        .ok_or("Could not find documents directory")?
        .join("3D-Model-Maker")
        .join("output");
    
    // Create if doesn't exist
    std::fs::create_dir_all(&output_path).map_err(|e| e.to_string())?;
    
    // Open in file explorer
    open_file_in_explorer(output_path.to_string_lossy().to_string()).await?;
    
    Ok(output_path.to_string_lossy().to_string())
}

#[tauri::command]
async fn open_in_browser(url: Option<String>) -> Result<(), String> {
    let target_url = url.unwrap_or_else(|| "http://127.0.0.1:8000".to_string());
    
    #[cfg(target_os = "windows")]
    {
        std::process::Command::new("cmd")
            .args(&["/C", "start", &target_url])
            .spawn()
            .map_err(|e| e.to_string())?;
    }
    
    #[cfg(target_os = "macos")]
    {
        std::process::Command::new("open")
            .arg(&target_url)
            .spawn()
            .map_err(|e| e.to_string())?;
    }
    
    #[cfg(target_os = "linux")]
    {
        std::process::Command::new("xdg-open")
            .arg(&target_url)
            .spawn()
            .map_err(|e| e.to_string())?;
    }
    
    Ok(())
}

#[tauri::command]
async fn open_folder_dialog() -> Result<Option<String>, String> {
    // This is a simplified version - actual implementation would use the dialog plugin
    Ok(None)
}

#[tauri::command]
async fn open_file_in_explorer(path: String) -> Result<(), String> {
    #[cfg(target_os = "windows")]
    {
        std::process::Command::new("explorer")
            .args(&["/select,", &path])
            .spawn()
            .map_err(|e| e.to_string())?;
    }
    
    #[cfg(target_os = "macos")]
    {
        std::process::Command::new("open")
            .args(&["-R", &path])
            .spawn()
            .map_err(|e| e.to_string())?;
    }
    
    #[cfg(target_os = "linux")]
    {
        std::process::Command::new("xdg-open")
            .arg(std::path::Path::new(&path).parent().unwrap_or(std::path::Path::new("/")))
            .spawn()
            .map_err(|e| e.to_string())?;
    }
    
    Ok(())
}

fn main() {
    let app_state = AppState {
        backend_process: Mutex::new(None),
        backend_url: "http://127.0.0.1:8000".to_string(),
    };

    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_os::init())
        .plugin(tauri_plugin_process::init())
        .manage(app_state)
        .setup(|app| {
            // Create system tray
            let show_item = MenuItem::with_id(app, "show", "Show Window", true, None::<&str>)?;
            let start_backend_item = MenuItem::with_id(app, "start_backend", "Start Backend", true, None::<&str>)?;
            let stop_backend_item = MenuItem::with_id(app, "stop_backend", "Stop Backend", true, None::<&str>)?;
            let quit_item = MenuItem::with_id(app, "quit", "Quit", true, None::<&str>)?;
            
            let menu = Menu::with_items(app, &[&show_item, &start_backend_item, &stop_backend_item, &quit_item])?;

            let _tray = TrayIconBuilder::new()
                .menu(&menu)
                .icon(app.default_window_icon().unwrap().clone())
                .on_menu_event(|app, event| match event.id.as_ref() {
                    "show" => {
                        if let Some(window) = app.get_webview_window("main") {
                            let _ = window.show();
                            let _ = window.set_focus();
                        }
                    }
                    "start_backend" => {
                        let app_handle = app.clone();
                        tauri::async_runtime::spawn(async move {
                            let state = app_handle.state::<AppState>();
                            let _ = start_backend(state).await;
                        });
                    }
                    "stop_backend" => {
                        let app_handle = app.clone();
                        tauri::async_runtime::spawn(async move {
                            let state = app_handle.state::<AppState>();
                            let _ = stop_backend(state).await;
                        });
                    }
                    "quit" => {
                        app.exit(0);
                    }
                    _ => {}
                })
                .on_tray_icon_event(|tray, event| {
                    if let TrayIconEvent::Click {
                        button: MouseButton::Left,
                        button_state: MouseButtonState::Up,
                        ..
                    } = event
                    {
                        let app = tray.app_handle();
                        if let Some(window) = app.get_webview_window("main") {
                            let _ = window.show();
                            let _ = window.set_focus();
                        }
                    }
                })
                .build(app)?;

            Ok(())
        })
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                // Hide window instead of closing on close button
                window.hide().unwrap();
                api.prevent_close();
            }
        })
        .invoke_handler(tauri::generate_handler![
            get_hardware_info,
            start_backend,
            stop_backend,
            check_backend_status,
            open_output_folder,
            open_in_browser,
            open_folder_dialog,
            open_file_in_explorer,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
